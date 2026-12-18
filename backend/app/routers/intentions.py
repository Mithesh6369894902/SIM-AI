import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_active_owner_id, owner_filter
from app.database import get_db
from app.engines.info_debt import evaluate_information_sufficiency
from app.engines.intent_dna import compute_intention_progress, validate_intention_transition
from app.models import Intention, Requirement, SavedContent
from app.schemas import (
    IntentionCreate,
    IntentionOut,
    IntentionUpdate,
    OutcomeConfirmRequest,
    RequirementCreate,
    RequirementOut,
    RequirementUpdate,
)

router = APIRouter(prefix="/api/intentions", tags=["intentions"])


def _to_intention_out(db: Session, intent: Intention) -> IntentionOut:
    try:
        constraints = json.loads(intent.constraints_json or "[]")
    except Exception:
        constraints = []
    reqs = list(intent.requirements)
    linked = db.query(SavedContent).filter(SavedContent.intention_id == intent.id).all()
    suff = evaluate_information_sufficiency(intent, reqs, linked)
    return IntentionOut(
        id=intent.id,
        title=intent.title,
        goal=intent.goal,
        constraints=constraints,
        status=intent.status,
        progress=intent.progress,
        completion_evidence=intent.completion_evidence,
        is_demo=intent.is_demo,
        created_at=intent.created_at,
        updated_at=intent.updated_at,
        requirements=[RequirementOut.model_validate(r) for r in reqs],
        linked_content_count=len(linked),
        sufficiency_summary=suff,
    )


@router.get("", response_model=list[IntentionOut])
def list_intentions(
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(Intention)
        .filter(owner_filter(Intention.user_id, owner_id))
        .order_by(Intention.updated_at.desc())
        .all()
    )
    return [_to_intention_out(db, r) for r in rows]


@router.post("", response_model=IntentionOut)
def create_intention(
    payload: IntentionCreate,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    intent = Intention(
        user_id=owner_id,
        title=payload.title.strip(),
        goal=payload.goal.strip(),
        constraints_json=json.dumps(payload.constraints),
        status="created",
        progress=10.0,
        is_demo=False,
    )
    db.add(intent)
    db.flush()

    for req in payload.initial_requirements:
        db.add(
            Requirement(
                intention_id=intent.id,
                description=req.description.strip(),
                category=req.category,
                status="unresolved",
            )
        )

    db.commit()
    db.refresh(intent)
    intent.progress = compute_intention_progress(intent, list(intent.requirements))
    db.commit()
    db.refresh(intent)
    return _to_intention_out(db, intent)


@router.get("/{intention_id}", response_model=IntentionOut)
def get_intention(
    intention_id: int,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    intent = (
        db.query(Intention)
        .filter(Intention.id == intention_id, owner_filter(Intention.user_id, owner_id))
        .first()
    )
    if not intent:
        raise HTTPException(status_code=404, detail="Intention not found.")
    return _to_intention_out(db, intent)


@router.patch("/{intention_id}", response_model=IntentionOut)
def update_intention(
    intention_id: int,
    payload: IntentionUpdate,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    intent = (
        db.query(Intention)
        .filter(Intention.id == intention_id, owner_filter(Intention.user_id, owner_id))
        .first()
    )
    if not intent:
        raise HTTPException(status_code=404, detail="Intention not found.")

    if payload.title is not None:
        intent.title = payload.title.strip()
    if payload.goal is not None:
        intent.goal = payload.goal.strip()
    if payload.constraints is not None:
        intent.constraints_json = json.dumps(payload.constraints)
    if payload.completion_evidence is not None:
        intent.completion_evidence = payload.completion_evidence.strip()

    if payload.status is not None and payload.status != intent.status:
        validate_intention_transition(
            intent,
            payload.status,
            completion_evidence=payload.completion_evidence,
            confirmed_by_user=(payload.status == "completed_with_user_confirmation"),
        )
        intent.status = payload.status

    if payload.progress is not None:
        intent.progress = payload.progress
    else:
        intent.progress = compute_intention_progress(intent, list(intent.requirements))

    db.commit()
    db.refresh(intent)
    return _to_intention_out(db, intent)


@router.post("/{intention_id}/confirm-outcome", response_model=IntentionOut)
def confirm_outcome(
    intention_id: int,
    payload: OutcomeConfirmRequest,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    intent = (
        db.query(Intention)
        .filter(Intention.id == intention_id, owner_filter(Intention.user_id, owner_id))
        .first()
    )
    if not intent:
        raise HTTPException(status_code=404, detail="Intention not found.")

    if not payload.confirmed_by_user:
        raise HTTPException(status_code=400, detail="Outcome closure requires user confirmation.")

    evidence = (payload.completion_evidence or "").strip()
    target_status = (
        "completed_with_verified_evidence"
        if len(evidence) >= 5
        else "completed_with_user_confirmation"
    )
    validate_intention_transition(
        intent,
        target_status,
        completion_evidence=evidence,
        confirmed_by_user=payload.confirmed_by_user,
    )
    intent.status = target_status
    if evidence:
        intent.completion_evidence = evidence
    intent.progress = 100.0
    db.commit()
    db.refresh(intent)
    return _to_intention_out(db, intent)


@router.post("/{intention_id}/requirements", response_model=RequirementOut)
def add_requirement(
    intention_id: int,
    payload: RequirementCreate,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    intent = (
        db.query(Intention)
        .filter(Intention.id == intention_id, owner_filter(Intention.user_id, owner_id))
        .first()
    )
    if not intent:
        raise HTTPException(status_code=404, detail="Intention not found.")

    req = Requirement(
        intention_id=intention_id,
        description=payload.description.strip(),
        category=payload.category,
        status="unresolved",
    )
    db.add(req)
    db.flush()
    intent.progress = compute_intention_progress(intent, list(intent.requirements) + [req])
    db.commit()
    db.refresh(req)
    return RequirementOut.model_validate(req)


@router.patch("/{intention_id}/requirements/{req_id}", response_model=RequirementOut)
def update_requirement(
    intention_id: int,
    req_id: int,
    payload: RequirementUpdate,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    intent = (
        db.query(Intention)
        .filter(Intention.id == intention_id, owner_filter(Intention.user_id, owner_id))
        .first()
    )
    if not intent:
        raise HTTPException(status_code=404, detail="Intention not found.")
    req = (
        db.query(Requirement)
        .filter(Requirement.id == req_id, Requirement.intention_id == intention_id)
        .first()
    )
    if not req:
        raise HTTPException(status_code=404, detail="Requirement not found.")

    req.status = payload.status
    req.resolved_by_content_id = payload.resolved_by_content_id
    db.flush()

    intent = db.query(Intention).filter(Intention.id == intention_id).first()
    if intent:
        reqs = list(intent.requirements)
        if intent.status in ("created", "in_progress", "information_insufficient", "information_sufficient"):
            linked = db.query(SavedContent).filter(SavedContent.intention_id == intent.id).all()
            suff = evaluate_information_sufficiency(intent, reqs, linked)
            intent.status = suff["recommended_status"]
        intent.progress = compute_intention_progress(intent, reqs)

    db.commit()
    db.refresh(req)
    return RequirementOut.model_validate(req)


@router.delete("/{intention_id}")
def delete_intention(
    intention_id: int,
    owner_id: int | None = Depends(get_active_owner_id),
    db: Session = Depends(get_db),
):
    intent = (
        db.query(Intention)
        .filter(Intention.id == intention_id, owner_filter(Intention.user_id, owner_id))
        .first()
    )
    if not intent:
        raise HTTPException(status_code=404, detail="Intention not found.")
    db.delete(intent)
    db.commit()
    return {"deleted": True, "id": intention_id}
