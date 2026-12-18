import json
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.auth import get_active_owner_id, owner_filter
from app.capabilities import detect_capability
from app.config import settings
from app.database import SessionLocal, get_db
from app.engines.orchestrator import CORE_SYSTEM_PROMPT, build_reasoning_context
from app.models import AppSetting, Conversation, Message, User
from app.providers import ProviderError, authorize_and_select_provider
from app.schemas import (
    ChatRequest,
    ChatResponse,
    ConversationCreate,
    ConversationDetailOut,
    ConversationOut,
    ConversationPinUpdate,
    ConversationRename,
    MessageEditRequest,
    MessageOut,
)

router = APIRouter(prefix="/api", tags=["chat"])


def _get_runtime_llm_config(db: Session, requested_model: str | None) -> tuple[str, str]:
    url_row = db.query(AppSetting).filter(AppSetting.key == "ollama_base_url").first()
    model_row = db.query(AppSetting).filter(AppSetting.key == "default_model").first()
    base_url = url_row.value if url_row else settings.ollama_base_url
    model = requested_model or (model_row.value if model_row else settings.default_model)
    return base_url, model


def _check_and_increment_cloud_quota(db: Session, owner_id: int | None) -> None:
    if owner_id is None:
        return
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    # Reset daily counter atomically when date rolls over
    db.query(User).filter(User.id == owner_id, User.quota_reset_date != today).update(
        {"quota_reset_date": today, "daily_cloud_requests": 0},
        synchronize_session=False,
    )
    # Atomic conditional increment prevents concurrent requests bypassing the limit
    updated = (
        db.query(User)
        .filter(
            User.id == owner_id,
            User.daily_cloud_requests < settings.daily_cloud_request_limit,
        )
        .update(
            {"daily_cloud_requests": User.daily_cloud_requests + 1},
            synchronize_session=False,
        )
    )
    db.commit()
    if updated == 0:
        raise HTTPException(
            status_code=429,
            detail=f"Daily cloud AI quota reached ({settings.daily_cloud_request_limit} requests/day).",
        )


def _ensure_conversation(
    db: Session, conv_id: int | None, first_message: str, owner_id: int | None = None
) -> Conversation:
    if conv_id is not None:
        conv = (
            db.query(Conversation)
            .filter(Conversation.id == conv_id, owner_filter(Conversation.user_id, owner_id))
            .first()
        )
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found.")
        return conv

    title = first_message.strip().splitlines()[0][:55]
    if len(first_message.strip()) > 55:
        title += "..."
    conv = Conversation(user_id=owner_id, title=title or "New Conversation")
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv


@router.get("/conversations", response_model=list[ConversationOut])
def list_conversations(
    q: str | None = None,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    query = db.query(Conversation).filter(owner_filter(Conversation.user_id, owner_id))
    if q and q.strip():
        query = query.filter(Conversation.title.ilike(f"%{q.strip()}%"))
    convs = query.order_by(Conversation.is_pinned.desc(), Conversation.updated_at.desc()).all()
    return [
        ConversationOut(
            id=c.id,
            title=c.title,
            is_pinned=bool(c.is_pinned),
            created_at=c.created_at,
            updated_at=c.updated_at,
            message_count=len(c.messages),
        )
        for c in convs
    ]


@router.post("/conversations", response_model=ConversationOut)
def create_conversation(
    payload: ConversationCreate,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    conv = Conversation(user_id=owner_id, title=payload.title.strip())
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return ConversationOut(
        id=conv.id,
        title=conv.title,
        is_pinned=bool(conv.is_pinned),
        created_at=conv.created_at,
        updated_at=conv.updated_at,
        message_count=0,
    )


@router.get("/conversations/{conv_id}", response_model=ConversationDetailOut)
def get_conversation(
    conv_id: int,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    conv = (
        db.query(Conversation)
        .filter(Conversation.id == conv_id, owner_filter(Conversation.user_id, owner_id))
        .first()
    )
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return ConversationDetailOut(
        id=conv.id,
        title=conv.title,
        is_pinned=bool(conv.is_pinned),
        created_at=conv.created_at,
        updated_at=conv.updated_at,
        message_count=len(conv.messages),
        messages=[MessageOut.model_validate(m) for m in conv.messages],
    )


@router.patch("/conversations/{conv_id}", response_model=ConversationOut)
def rename_conversation(
    conv_id: int,
    payload: ConversationRename,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    conv = (
        db.query(Conversation)
        .filter(Conversation.id == conv_id, owner_filter(Conversation.user_id, owner_id))
        .first()
    )
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    conv.title = payload.title.strip()
    db.commit()
    db.refresh(conv)
    return ConversationOut(
        id=conv.id,
        title=conv.title,
        is_pinned=bool(conv.is_pinned),
        created_at=conv.created_at,
        updated_at=conv.updated_at,
        message_count=len(conv.messages),
    )


@router.patch("/conversations/{conv_id}/pin", response_model=ConversationOut)
def pin_conversation(
    conv_id: int,
    payload: ConversationPinUpdate,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    conv = (
        db.query(Conversation)
        .filter(Conversation.id == conv_id, owner_filter(Conversation.user_id, owner_id))
        .first()
    )
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    conv.is_pinned = payload.is_pinned
    db.commit()
    db.refresh(conv)
    return ConversationOut(
        id=conv.id,
        title=conv.title,
        is_pinned=bool(conv.is_pinned),
        created_at=conv.created_at,
        updated_at=conv.updated_at,
        message_count=len(conv.messages),
    )


@router.patch("/conversations/{conv_id}/messages/{msg_id}", response_model=ConversationDetailOut)
def edit_user_message(
    conv_id: int,
    msg_id: int,
    payload: MessageEditRequest,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    conv = (
        db.query(Conversation)
        .filter(Conversation.id == conv_id, owner_filter(Conversation.user_id, owner_id))
        .first()
    )
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    target = (
        db.query(Message)
        .filter(Message.id == msg_id, Message.conversation_id == conv_id)
        .first()
    )
    if not target or target.role != "user":
        raise HTTPException(status_code=400, detail="Only user messages can be edited.")

    target.content = payload.content.strip()
    # Remove all later messages to keep conversation context consistent
    db.query(Message).filter(
        Message.conversation_id == conv_id,
        Message.id > target.id,
    ).delete()
    db.commit()
    db.refresh(conv)
    return ConversationDetailOut(
        id=conv.id,
        title=conv.title,
        is_pinned=bool(conv.is_pinned),
        created_at=conv.created_at,
        updated_at=conv.updated_at,
        message_count=len(conv.messages),
        messages=[MessageOut.model_validate(m) for m in conv.messages],
    )


@router.delete("/conversations/{conv_id}")
def delete_conversation(
    conv_id: int,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    conv = (
        db.query(Conversation)
        .filter(Conversation.id == conv_id, owner_filter(Conversation.user_id, owner_id))
        .first()
    )
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    db.delete(conv)
    db.commit()
    return {"deleted": True, "id": conv_id}


def _build_cloud_safe_context(
    db: Session,
    payload: ChatRequest,
    conv_id: int,
    owner_id: int | None = None,
) -> dict:
    """Build bounded cloud context without leaking local saved content, intentions, or local-only turns."""
    cap = detect_capability(payload.message, payload.capability_id)
    if payload.include_local_memory:
        return build_reasoning_context(
            db=db,
            user_query=payload.message,
            conversation_id=conv_id,
            manual_capability_id=payload.capability_id,
            intention_id=payload.intention_id,
            top_k_memory=payload.top_k_memory,
            owner_id=owner_id,
        )

    # Only include recent turns from this conversation that were already cloud-approved
    prior = (
        db.query(Message)
        .filter(Message.conversation_id == conv_id)
        .order_by(Message.created_at.desc())
        .limit(8)
        .all()
    )
    cloud_turns: list[dict[str, str]] = []
    for m in reversed(prior):
        if m.metadata_json:
            try:
                meta = json.loads(m.metadata_json)
                if meta.get("provider") == "cloud":
                    cloud_turns.append({"role": m.role, "content": m.content[:2000]})
            except Exception:
                pass
    cap_line = (
        f"\n\nOPTIONAL CAPABILITY FOCUS: #{cap.number} {cap.name} — {cap.reasoning_focus}"
        if cap.id != "general_chat"
        else ""
    )
    system_prompt = f"{CORE_SYSTEM_PROMPT}{cap_line}"
    llm_messages = [{"role": "system", "content": system_prompt}, *cloud_turns, {"role": "user", "content": payload.message.strip()}]
    return {
        "capability": cap,
        "retrieved_content_ids": [],
        "follow_up_questions": [],
        "llm_messages": llm_messages,
    }


@router.post("/chat", response_model=ChatResponse)
async def chat_sync(
    payload: ChatRequest,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    base_url, model = _get_runtime_llm_config(db, payload.model)
    provider = authorize_and_select_provider(
        payload.provider,
        context_mode="intelligence",
        cloud_consent=payload.cloud_consent,
        ollama_base_url=base_url,
        ollama_model=model,
    )
    if payload.provider == "cloud":
        _check_and_increment_cloud_quota(db, owner_id)
    conv = _ensure_conversation(db, payload.conversation_id, payload.message, owner_id=owner_id)
    if payload.provider == "cloud":
        ctx = _build_cloud_safe_context(db, payload, conv.id, owner_id=owner_id)
    else:
        ctx = build_reasoning_context(
            db=db,
            user_query=payload.message,
            conversation_id=conv.id,
            manual_capability_id=payload.capability_id,
            intention_id=payload.intention_id,
            top_k_memory=payload.top_k_memory,
            owner_id=owner_id,
        )
    cap = ctx["capability"]

    user_meta = {"provider": payload.provider}
    user_msg = Message(
        conversation_id=conv.id,
        role="user",
        content=payload.message.strip(),
        capability_id=cap.id,
        metadata_json=json.dumps(user_meta),
    )
    db.add(user_msg)
    db.commit()
    db.refresh(user_msg)

    try:
        reply_text = await provider.complete_chat(
            messages=ctx["llm_messages"],
            model=payload.model if payload.provider == "local" else None,
            temperature=payload.temperature,
        )
    except ProviderError as exc:
        raise HTTPException(status_code=503, detail=exc.message)
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"LLM service unavailable: {exc}",
        )

    meta = {
        "provider": payload.provider,
        "capability_id": cap.id,
        "capability_name": cap.name,
        "retrieved_content_ids": ctx["retrieved_content_ids"],
        "follow_up_questions": ctx["follow_up_questions"],
    }
    assistant_msg = Message(
        conversation_id=conv.id,
        role="assistant",
        content=reply_text,
        capability_id=cap.id,
        metadata_json=json.dumps(meta),
    )
    db.add(assistant_msg)
    db.commit()
    db.refresh(assistant_msg)

    return ChatResponse(
        conversation_id=conv.id,
        user_message=MessageOut.model_validate(user_msg),
        assistant_message=MessageOut.model_validate(assistant_msg),
        capability_id=cap.id,
        capability_name=cap.name,
        retrieved_content_ids=ctx["retrieved_content_ids"],
        follow_up_questions=ctx["follow_up_questions"],
    )


@router.post("/chat/stream")
async def chat_stream(
    payload: ChatRequest,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    base_url, model = _get_runtime_llm_config(db, payload.model)
    provider = authorize_and_select_provider(
        payload.provider,
        context_mode="intelligence",
        cloud_consent=payload.cloud_consent,
        ollama_base_url=base_url,
        ollama_model=model,
    )
    if payload.provider == "cloud":
        _check_and_increment_cloud_quota(db, owner_id)
    conv = _ensure_conversation(db, payload.conversation_id, payload.message, owner_id=owner_id)
    if payload.provider == "cloud":
        ctx = _build_cloud_safe_context(db, payload, conv.id, owner_id=owner_id)
    else:
        ctx = build_reasoning_context(
            db=db,
            user_query=payload.message,
            conversation_id=conv.id,
            manual_capability_id=payload.capability_id,
            intention_id=payload.intention_id,
            top_k_memory=payload.top_k_memory,
            owner_id=owner_id,
        )
    cap = ctx["capability"]

    user_msg = Message(
        conversation_id=conv.id,
        role="user",
        content=payload.message.strip(),
        capability_id=cap.id,
        metadata_json=json.dumps({"provider": payload.provider}),
    )
    db.add(user_msg)
    db.commit()
    db.refresh(user_msg)

    conv_id = conv.id
    user_msg_id = user_msg.id
    retrieved_ids = ctx["retrieved_content_ids"]
    follow_ups = ctx["follow_up_questions"]
    llm_messages = ctx["llm_messages"]

    async def event_generator():
        if payload.provider == "local":
            yield f"data: {json.dumps({'type': 'stage', 'stage': 'Retrieving relevant memory'})}\n\n"
        init_payload = {
            "type": "meta",
            "conversation_id": conv_id,
            "user_message_id": user_msg_id,
            "provider": payload.provider,
            "capability_id": cap.id,
            "capability_name": cap.name,
            "retrieved_content_ids": retrieved_ids,
            "follow_up_questions": follow_ups,
        }
        yield f"data: {json.dumps(init_payload)}\n\n"
        yield f"data: {json.dumps({'type': 'stage', 'stage': 'Preparing response'})}\n\n"

        full_text_parts: list[str] = []
        try:
            async for token in provider.stream_chat(
                messages=llm_messages,
                model=payload.model if payload.provider == "local" else None,
                temperature=payload.temperature,
            ):
                full_text_parts.append(token)
                yield f"data: {json.dumps({'type': 'token', 'content': token})}\n\n"
        except ProviderError as exc:
            yield f"data: {json.dumps({'type': 'error', 'error': exc.message, 'error_code': exc.code, 'fallback_available': exc.fallback_available})}\n\n"
            return
        except Exception as exc:
            err_msg = f"Provider unavailable ({payload.provider}): {exc}"
            yield f"data: {json.dumps({'type': 'error', 'error': err_msg, 'fallback_available': payload.provider == 'cloud'})}\n\n"
            return

        final_content = "".join(full_text_parts).strip()
        if final_content:
            meta = {
                "provider": payload.provider,
                "capability_id": cap.id,
                "capability_name": cap.name,
                "retrieved_content_ids": retrieved_ids,
                "follow_up_questions": follow_ups,
            }
            with SessionLocal() as stream_db:
                assistant_msg = Message(
                    conversation_id=conv_id,
                    role="assistant",
                    content=final_content,
                    capability_id=cap.id,
                    metadata_json=json.dumps(meta),
                )
                stream_db.add(assistant_msg)
                stream_db.commit()
                stream_db.refresh(assistant_msg)
                assistant_msg_id = assistant_msg.id
            yield f"data: {json.dumps({'type': 'done', 'assistant_message_id': assistant_msg_id})}\n\n"
        else:
            yield f"data: {json.dumps({'type': 'done', 'assistant_message_id': None})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
