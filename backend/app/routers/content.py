import io
import json
from pathlib import Path
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.auth import get_active_owner_id, owner_filter
from app.config import settings
from app.database import get_db
from app.engines.embeddings import embedding_engine
from app.engines.info_debt import detect_information_debt_from_text
from app.engines.knowledge_delta import analyze_knowledge_delta, extract_concepts
from app.models import Intention, KnowledgeDeltaRecord, Requirement, SavedContent
from app.schemas import ContentCreate, ContentOut, ContentSearchHit, ContentSearchRequest

router = APIRouter(prefix="/api/content", tags=["content"])


def _to_content_out(item: SavedContent) -> ContentOut:
    try:
        concepts = json.loads(item.concepts_json or "[]")
    except Exception:
        concepts = []
    return ContentOut(
        id=item.id,
        title=item.title,
        text=item.text,
        source_url=item.source_url,
        platform=item.platform,
        timestamp=item.timestamp,
        user_purpose=item.user_purpose,
        intention_id=item.intention_id,
        concepts=concepts,
        is_demo=item.is_demo,
        created_at=item.created_at,
    )


def _persist_content(
    db: Session,
    title: str,
    text: str,
    source_url: str | None,
    platform: str,
    user_purpose: str | None,
    intention_id: int | None,
    owner_id: int | None = None,
) -> dict:
    if intention_id is not None:
        intent = (
            db.query(Intention)
            .filter(Intention.id == intention_id, owner_filter(Intention.user_id, owner_id))
            .first()
        )
        if not intent:
            raise HTTPException(status_code=404, detail="Linked intention not found.")

    existing = db.query(SavedContent).filter(owner_filter(SavedContent.user_id, owner_id)).all()
    hist_hits = embedding_engine.search(
        text, [(c.id, c.embedding_json) for c in existing], top_k=5
    )
    existing_map = {c.id: c for c in existing}
    historical_texts = [
        (existing_map[cid].title, existing_map[cid].text)
        for cid, score in hist_hits
        if cid in existing_map and score > 0.1
    ]

    delta = analyze_knowledge_delta(f"{title}\n{text}", historical_texts)
    concepts = delta.extracted_concepts or extract_concepts(f"{title} {text}")
    emb = embedding_engine.embed_text(f"{title}\n{text}\n{user_purpose or ''}")

    record = SavedContent(
        user_id=owner_id,
        title=title.strip(),
        text=text.strip(),
        source_url=source_url,
        platform=platform.strip(),
        user_purpose=user_purpose.strip() if user_purpose else None,
        intention_id=intention_id,
        concepts_json=json.dumps(concepts),
        embedding_json=json.dumps(emb),
        is_demo=False,
    )
    db.add(record)
    db.flush()

    delta_row = KnowledgeDeltaRecord(
        user_id=owner_id,
        content_id=record.id,
        intention_id=intention_id,
        repeated_concepts_json=json.dumps(delta.repeated_concepts),
        new_concepts_json=json.dumps(delta.new_concepts),
        complementary_json=json.dumps(delta.complementary_info),
        conflicting_json=json.dumps(delta.conflicting_info),
        unsupported_json=json.dumps(delta.unsupported_assumptions),
    )
    db.add(delta_row)

    detected_debts = detect_information_debt_from_text(text)
    if intention_id is not None and detected_debts:
        for cat, desc in detected_debts[:3]:
            db.add(
                Requirement(
                    intention_id=intention_id,
                    description=desc,
                    category=cat,
                    status="unresolved",
                )
            )

    db.commit()
    db.refresh(record)

    return {
        "content": _to_content_out(record),
        "knowledge_delta": {
            "repeated_concepts": delta.repeated_concepts,
            "new_concepts": delta.new_concepts,
            "complementary_info": delta.complementary_info,
            "conflicting_info": delta.conflicting_info,
            "unsupported_assumptions": delta.unsupported_assumptions,
        },
        "detected_debts": [
            {"category": cat, "description": desc} for cat, desc in detected_debts
        ],
    }


@router.get("", response_model=list[ContentOut])
def list_content(
    platform: str | None = None,
    intention_id: int | None = None,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    q = db.query(SavedContent).filter(owner_filter(SavedContent.user_id, owner_id))
    if platform:
        q = q.filter(SavedContent.platform == platform)
    if intention_id is not None:
        q = q.filter(SavedContent.intention_id == intention_id)
    rows = q.order_by(SavedContent.created_at.desc()).all()
    return [_to_content_out(r) for r in rows]


@router.post("")
def create_content(
    payload: ContentCreate,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    return _persist_content(
        db=db,
        title=payload.title,
        text=payload.text,
        source_url=payload.source_url,
        platform=payload.platform,
        user_purpose=payload.user_purpose,
        intention_id=payload.intention_id,
        owner_id=owner_id,
    )


@router.post("/upload")
async def upload_content_file(
    file: UploadFile = File(...),
    title: str | None = Form(default=None),
    platform: str = Form(default="Uploaded Document"),
    user_purpose: str | None = Form(default=None),
    intention_id: int | None = Form(default=None),
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    safe_name = Path(file.filename or "upload.txt").name
    if not safe_name or ".." in safe_name or "/" in safe_name or "\\" in safe_name:
        raise HTTPException(status_code=400, detail="Invalid filename.")

    ext = Path(safe_name).suffix.lower()
    if ext not in settings.allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed: {', '.join(settings.allowed_extensions)}",
        )

    raw = await file.read()
    if len(raw) > settings.max_upload_size_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds maximum size of {settings.max_upload_size_bytes // (1024 * 1024)} MB.",
        )
    if len(raw) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    extracted_text = ""
    if ext in (".txt", ".md"):
        try:
            extracted_text = raw.decode("utf-8")
        except UnicodeDecodeError:
            extracted_text = raw.decode("latin-1", errors="replace")
    elif ext == ".pdf":
        try:
            from pypdf import PdfReader

            reader = PdfReader(io.BytesIO(raw))
            pages = [page.extract_text() or "" for page in reader.pages]
            extracted_text = "\n\n".join(p.strip() for p in pages if p.strip())
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Could not extract text from PDF: {exc}")

    if not extracted_text.strip():
        raise HTTPException(status_code=400, detail="No readable text found in uploaded file.")

    return _persist_content(
        db=db,
        title=(title or safe_name)[:250],
        text=extracted_text[:50000],
        source_url=None,
        platform=platform,
        user_purpose=user_purpose,
        intention_id=intention_id,
        owner_id=owner_id,
    )


@router.post("/search", response_model=list[ContentSearchHit])
def semantic_search_content(
    payload: ContentSearchRequest,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    q = db.query(SavedContent).filter(owner_filter(SavedContent.user_id, owner_id))
    if payload.platform:
        q = q.filter(SavedContent.platform == payload.platform)
    if payload.intention_id is not None:
        q = q.filter(SavedContent.intention_id == payload.intention_id)

    rows = q.all()
    if not rows:
        return []

    hits = embedding_engine.search(
        payload.query, [(r.id, r.embedding_json) for r in rows], top_k=payload.top_k
    )
    row_map = {r.id: r for r in rows}
    return [
        ContentSearchHit(content=_to_content_out(row_map[cid]), score=score)
        for cid, score in hits
        if cid in row_map
    ]


@router.patch("/{content_id}", response_model=ContentOut)
def update_content(
    content_id: int,
    payload: ContentCreate,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    row = (
        db.query(SavedContent)
        .filter(SavedContent.id == content_id, owner_filter(SavedContent.user_id, owner_id))
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Content not found.")
    if payload.intention_id is not None:
        intent = (
            db.query(Intention)
            .filter(Intention.id == payload.intention_id, owner_filter(Intention.user_id, owner_id))
            .first()
        )
        if not intent:
            raise HTTPException(status_code=404, detail="Linked intention not found.")

    row.title = payload.title.strip()
    row.text = payload.text.strip()
    row.source_url = payload.source_url
    row.platform = payload.platform.strip()
    row.user_purpose = payload.user_purpose.strip() if payload.user_purpose else None
    row.intention_id = payload.intention_id
    concepts = extract_concepts(f"{row.title} {row.text}")
    emb = embedding_engine.embed_text(f"{row.title}\n{row.text}\n{row.user_purpose or ''}")
    row.concepts_json = json.dumps(concepts)
    row.embedding_json = json.dumps(emb)
    db.commit()
    db.refresh(row)
    return _to_content_out(row)


@router.delete("/{content_id}")
def delete_content(
    content_id: int,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    row = (
        db.query(SavedContent)
        .filter(SavedContent.id == content_id, owner_filter(SavedContent.user_id, owner_id))
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Content not found.")
    db.delete(row)
    db.commit()
    return {"deleted": True, "id": content_id}
