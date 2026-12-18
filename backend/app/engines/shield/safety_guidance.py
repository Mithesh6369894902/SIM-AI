"""Reviewed offline Safety Guidance Engine (Last reviewed: 2026-12-17)."""

from app.engines.shield.types import AssessmentLevel, SafetyIndicator

GUIDANCE_SOURCE_NOTE = (
    "Guidance reviewed 2026-12-17; aligned with eSafety Commissioner coercive-control & sextortion "
    "safety-by-design principles and India cybercrime reporting (cybercrime.gov.in / 1930)."
)


def build_safety_guidance(
    level: AssessmentLevel,
    indicators: list[SafetyIndicator],
) -> tuple[str | None, list[str]]:
    cats = {ind.category for ind in indicators}
    ind_ids = {ind.indicator_id for ind in indicators}

    immediate_guidance: str | None = None
    actions: list[str] = []

    if level == "urgent_safety_concern" or "immediate_physical_danger" in ind_ids:
        immediate_guidance = (
            "If you may be in immediate physical danger, prioritize moving to a safer location and "
            "contacting local emergency services (e.g., 112 in India). Use a trusted device if yours may be monitored."
        )

    if "threatguard" in cats:
        actions.extend([
            "Do not pay, comply with demands, or send additional images or personal details.",
            "Stop engaging; if safe, record account handles, dates, and URLs before blocking and reporting.",
            "Never copy or forward intimate images involving minors.",
            "In India, cyber harassment or blackmail can be reported at cybercrime.gov.in or helpline 1930.",
        ])

    if "mindguard" in cats:
        actions.extend([
            "You owe no one an immediate reply or proof of loyalty.",
            "Consider pausing the conversation and checking in with a trusted friend, family member, or counselor.",
        ])

    if "privacyguard" in cats:
        actions.extend([
            "Remove or avoid posting specific locations, schedules, contact numbers, or institutional IDs together.",
            "If any password, OTP, or login code was shared, change passwords immediately from a trusted device.",
        ])

    if "fraudguard" in cats:
        actions.extend([
            "Legitimate internships and employers do not require upfront registration fees or your OTP/passwords.",
            "Verify organizations independently through official websites rather than links sent in DMs.",
        ])

    if not actions:
        actions.append(
            "If something still feels uncomfortable, trust your judgment and talk to someone you trust."
        )

    # Deduplicate preserving order
    deduped = list(dict.fromkeys(actions))
    return immediate_guidance, deduped
