import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth import get_active_owner_id, owner_filter
from app.capabilities import CAPABILITIES
from app.database import get_db
from app.demo_data import clear_demo_dataset, load_demo_dataset
from app.engines.graph_builder import build_knowledge_graph
from app.models import Conversation, Intention, KnowledgeDeltaRecord, Message, Requirement, SavedContent
from app.schemas import CapabilityOut, DashboardStats, KnowledgeGraphOut

router = APIRouter(prefix="/api", tags=["analytics"])


@router.get("/capabilities", response_model=list[CapabilityOut])
def list_capabilities():
    return [
        CapabilityOut(
            id=c.id,
            number=c.number,
            name=c.name,
            short_description=c.short_description,
            suggested_prompt=c.suggested_prompt,
        )
        for c in CAPABILITIES
    ]


@router.get("/dashboard", response_model=DashboardStats)
def get_dashboard_stats(
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    contents = db.query(SavedContent).filter(owner_filter(SavedContent.user_id, owner_id)).all()
    intentions = db.query(Intention).filter(owner_filter(Intention.user_id, owner_id)).all()
    int_ids = [i.id for i in intentions]
    requirements = (
        db.query(Requirement).filter(Requirement.intention_id.in_(int_ids)).all() if int_ids else []
    )
    deltas = (
        db.query(KnowledgeDeltaRecord).filter(owner_filter(KnowledgeDeltaRecord.user_id, owner_id)).all()
    )
    conv_ids = [
        c.id for c in db.query(Conversation.id).filter(owner_filter(Conversation.user_id, owner_id)).all()
    ]
    messages = (
        db.query(Message)
        .filter(Message.role == "assistant", Message.conversation_id.in_(conv_ids))
        .all()
        if conv_ids
        else []
    )

    completed_statuses = {
        "completed_with_user_confirmation",
        "completed_with_verified_evidence",
    }
    completed_count = sum(1 for i in intentions if i.status in completed_statuses)
    abandoned_count = sum(1 for i in intentions if i.status == "abandoned")
    active_count = len(intentions) - completed_count - abandoned_count
    pending_reqs = sum(1 for r in requirements if r.status != "resolved")

    repeated_total = 0
    for d in deltas:
        try:
            repeated_total += len(json.loads(d.repeated_concepts_json or "[]"))
        except Exception:
            pass

    retrieved_solutions = 0
    for m in messages:
        if m.metadata_json:
            try:
                meta = json.loads(m.metadata_json)
                if meta.get("retrieved_content_ids"):
                    retrieved_solutions += 1
            except Exception:
                pass

    content_per_goal = [
        {
            "intention_id": i.id,
            "title": i.title,
            "status": i.status,
            "content_count": sum(1 for c in contents if c.intention_id == i.id),
            "progress": i.progress,
        }
        for i in intentions
    ]

    platform_counts: dict[str, int] = {}
    for c in contents:
        platform_counts[c.platform] = platform_counts.get(c.platform, 0) + 1
    platform_breakdown = [
        {"platform": k, "count": v} for k, v in sorted(platform_counts.items(), key=lambda kv: -kv[1])
    ]

    status_counts: dict[str, int] = {}
    for i in intentions:
        status_counts[i.status] = status_counts.get(i.status, 0) + 1
    status_breakdown = [{"status": k, "count": v} for k, v in status_counts.items()]

    demo_count = sum(1 for c in contents if c.is_demo) + sum(1 for i in intentions if i.is_demo)

    return DashboardStats(
        total_stored_content=len(contents),
        active_intentions=active_count,
        completed_intentions=completed_count,
        abandoned_intentions=abandoned_count,
        pending_information_requirements=pending_reqs,
        repeated_concepts_detected=repeated_total,
        retrieved_historical_solutions=retrieved_solutions,
        demo_items_count=demo_count,
        content_per_goal=content_per_goal,
        platform_breakdown=platform_breakdown,
        status_breakdown=status_breakdown,
    )


@router.get("/knowledge-graph", response_model=KnowledgeGraphOut)
def get_knowledge_graph(
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    data = build_knowledge_graph(db, owner_id=owner_id)
    return KnowledgeGraphOut(**data)


@router.post("/demo/load")
def api_load_demo(db: Session = Depends(get_db)):
    return load_demo_dataset(db)


@router.post("/demo/clear")
def api_clear_demo(db: Session = Depends(get_db)):
    return clear_demo_dataset(db)
