"""Information Debt Engine & Information Sufficiency Engine."""

import re
from typing import Any
from app.models import Intention, Requirement, SavedContent


def detect_information_debt_from_text(text: str) -> list[tuple[str, str]]:
    """
    Detect unresolved requirements from a text without inventing missing facts.
    Returns list of (category, description).
    """
    debts: list[tuple[str, str]] = []
    lower = (text or "").lower()

    # Missing tutorial steps / skipped sequence
    step_nums = [int(m) for m in re.findall(r"\bstep\s*(\d+)\b", lower)]
    if step_nums:
        expected = set(range(1, max(step_nums) + 1))
        missing = sorted(expected - set(step_nums))
        if missing:
            debts.append(
                ("missing_step", f"Tutorial references steps {sorted(set(step_nums))}, skipping step(s) {missing}.")
            )

    if any(p in lower for p in ("part 2", "continued in", "link in bio", "dm for", "comment for link")):
        debts.append(
            ("missing_step", "Content points to an external follow-up ('part 2' / 'link in bio') that is not included here.")
        )

    if any(p in lower for p in ("prerequisite", "assumes you already", "first install", "make sure you have")):
        debts.append(
            ("prerequisite", "Mentions prerequisite setup that should be verified before starting.")
        )

    # Unanswered questions
    for line in (text or "").splitlines():
        s = line.strip()
        if s.endswith("?") and len(s) > 12:
            debts.append(("unanswered_question", f"Open question in content: {s[:180]}"))
            if len([d for d in debts if d[0] == "unanswered_question"]) >= 2:
                break

    return debts[:5]


def evaluate_information_sufficiency(
    intention: Intention,
    requirements: list[Requirement],
    linked_contents: list[SavedContent],
) -> dict[str, Any]:
    """
    Determine whether available information addresses confirmed requirements.
    Never marks an intention completed merely because information is sufficient.
    """
    total_reqs = len(requirements)
    unresolved = [r for r in requirements if r.status != "resolved"]
    resolved = [r for r in requirements if r.status == "resolved"]

    has_content = len(linked_contents) > 0
    if total_reqs == 0:
        is_sufficient = has_content
        reason = (
            "Linked content exists and no unresolved requirements are logged; ready for user action."
            if has_content
            else "No linked content or resolved requirements yet."
        )
    else:
        is_sufficient = len(unresolved) == 0
        if is_sufficient:
            reason = "All tracked requirements are resolved. Goal still requires real-world action & user confirmation."
        else:
            reason = f"{len(unresolved)} unresolved requirement(s) remain before information is sufficient."

    return {
        "is_sufficient": is_sufficient,
        "total_requirements": total_reqs,
        "resolved_requirements": len(resolved),
        "unresolved_requirements": len(unresolved),
        "linked_content_count": len(linked_contents),
        "recommended_status": (
            "information_sufficient" if is_sufficient else "information_insufficient"
        ),
        "reason": reason,
    }
