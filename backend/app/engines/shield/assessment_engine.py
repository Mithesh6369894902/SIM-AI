"""Qualitative Assessment Engine: deterministic non-numeric safety classification."""

from app.engines.shield.types import AssessmentLevel, EscalationPattern, ParsedMessage, SafetyIndicator


def assess_safety_level(
    messages: list[ParsedMessage],
    indicators: list[SafetyIndicator],
    escalations: list[EscalationPattern],
) -> tuple[AssessmentLevel, list[str]]:
    """
    Determine qualitative assessment level and explicit uncertainty notes.
    Never outputs uncalibrated percentages or '100% safe' guarantees.
    """
    uncertainty: list[str] = []

    if not messages or (len(messages) == 1 and len(messages[0].minimized_text) < 12 and not indicators):
        uncertainty.append("Input is very short or lacks conversational context for reliable pattern assessment.")
        return "insufficient_context", uncertainty

    if all(m.speaker_uncertain for m in messages):
        uncertainty.append(
            "Speaker labels were not provided; cannot determine who said each line."
        )

    if any(m.is_quoted or m.is_historical_or_hypothetical for m in messages):
        uncertainty.append(
            "Some lines appear quoted, historical, hypothetical, or humorous; verify active context."
        )

    has_urgent = any(ind.severity == "urgent" for ind in indicators) or any(
        esc.severity == "urgent" for esc in escalations
    )
    if has_urgent:
        return "urgent_safety_concern", uncertainty

    high_count = sum(1 for ind in indicators if ind.severity == "high") + sum(
        1 for esc in escalations if esc.severity == "high"
    )
    mod_count = sum(1 for ind in indicators if ind.severity == "moderate")

    if high_count >= 1 or mod_count >= 2:
        return "elevated_concern", uncertainty

    if mod_count == 1:
        return "potential_concern", uncertainty

    low_non_hist = [
        ind for ind in indicators
        if ind.severity == "low" and ind.context_type == "direct"
    ]
    if low_non_hist:
        return "potential_concern", uncertainty

    # Purely quoted/historical/joke single low indicator -> do not over-escalate
    if indicators and not low_non_hist:
        uncertainty.append(
            "Only quoted, historical, or joke-framed low-severity patterns matched; no direct concern elevated."
        )
        return "no_clear_indicators_detected", uncertainty

    uncertainty.append(
        "No matching patterns were detected by deterministic rules; absence of indicators is not proof of safety."
    )
    return "no_clear_indicators_detected", uncertainty
