"""Intent DNA Engine and Outcome Closure Engine with deterministic state validation."""

from fastapi import HTTPException
from app.models import Intention, Requirement


VALID_STATUS_TRANSITIONS: dict[str, set[str]] = {
    "created": {
        "created",
        "in_progress",
        "information_insufficient",
        "information_sufficient",
        "action_attempted",
        "abandoned",
    },
    "in_progress": {
        "in_progress",
        "information_insufficient",
        "information_sufficient",
        "action_attempted",
        "completed_with_user_confirmation",
        "completed_with_verified_evidence",
        "abandoned",
    },
    "information_insufficient": {
        "information_insufficient",
        "in_progress",
        "information_sufficient",
        "action_attempted",
        "abandoned",
    },
    "information_sufficient": {
        "information_sufficient",
        "in_progress",
        "information_insufficient",
        "action_attempted",
        "completed_with_user_confirmation",
        "completed_with_verified_evidence",
        "abandoned",
    },
    "action_attempted": {
        "action_attempted",
        "in_progress",
        "information_insufficient",
        "information_sufficient",
        "completed_with_user_confirmation",
        "completed_with_verified_evidence",
        "abandoned",
    },
    "completed_with_user_confirmation": {
        "completed_with_user_confirmation",
        "in_progress",
        "completed_with_verified_evidence",
    },
    "completed_with_verified_evidence": {
        "completed_with_verified_evidence",
        "in_progress",
    },
    "abandoned": {
        "abandoned",
        "in_progress",
        "created",
    },
}


def validate_intention_transition(
    intention: Intention,
    new_status: str,
    completion_evidence: str | None = None,
    confirmed_by_user: bool = False,
) -> None:
    """Deterministic backend validation for Outcome Closure Engine state changes."""
    allowed = VALID_STATUS_TRANSITIONS.get(intention.status, set())
    if new_status not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid intention status transition from '{intention.status}' to '{new_status}'.",
        )

    if new_status == "completed_with_verified_evidence":
        ev = (completion_evidence or intention.completion_evidence or "").strip()
        if len(ev) < 5:
            raise HTTPException(
                status_code=400,
                detail="Verified evidence (at least 5 characters) is required to mark an intention completed_with_verified_evidence.",
            )

    if new_status == "completed_with_user_confirmation" and not confirmed_by_user:
        raise HTTPException(
            status_code=400,
            detail="Explicit user confirmation is required to mark an intention completed_with_user_confirmation.",
        )


def compute_intention_progress(intention: Intention, requirements: list[Requirement]) -> float:
    """Compute deterministic progress percentage without ever marking 100% completed automatically."""
    if intention.status in ("completed_with_user_confirmation", "completed_with_verified_evidence"):
        return 100.0
    if intention.status == "abandoned":
        return float(intention.progress or 0.0)

    if not requirements:
        base = {
            "created": 10.0,
            "in_progress": 35.0,
            "information_insufficient": 25.0,
            "information_sufficient": 70.0,
            "action_attempted": 85.0,
        }.get(intention.status, 20.0)
        return base

    resolved = sum(1 for r in requirements if r.status == "resolved")
    ratio = resolved / len(requirements)
    # Information sufficiency alone caps at 80% until action/closure happens
    capped = round(ratio * 75.0 + (10.0 if intention.status == "action_attempted" else 0.0), 1)
    return min(capped, 90.0)
