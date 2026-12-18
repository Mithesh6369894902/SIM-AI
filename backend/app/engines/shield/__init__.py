"""SIM Shield Contextual Safety Intelligence Package (Phase 4)."""

import time
from app.engines.shield.assessment_engine import assess_safety_level
from app.engines.shield.context_engine import build_conversation_context
from app.engines.shield.escalation_engine import analyze_escalations
from app.engines.shield.evidence_engine import deduplicate_indicators
from app.engines.shield.fraudguard import run_fraudguard
from app.engines.shield.mindguard import run_mindguard
from app.engines.shield.privacyguard import run_privacyguard
from app.engines.shield.safety_guidance import GUIDANCE_SOURCE_NOTE, build_safety_guidance
from app.engines.shield.threatguard import run_threatguard


def run_contextual_safety_analysis(raw_text: str, include_masked_text: bool = True) -> dict:
    """
    Execute all four Shield engines + Escalation + Qualitative Assessment + Guidance
    completely in ephemeral memory without persistence.
    """
    t0 = time.perf_counter()
    messages = []
    try:
        messages, privacy_summary = build_conversation_context(raw_text)

        raw_indicators = (
            run_mindguard(messages)
            + run_threatguard(messages)
            + run_privacyguard(messages)
            + run_fraudguard(messages)
        )
        indicators = deduplicate_indicators(raw_indicators)
        escalations = analyze_escalations(messages, indicators)
        level, uncertainty = assess_safety_level(messages, indicators, escalations)
        immediate_guidance, recommended_actions = build_safety_guidance(level, indicators)

        evidence_positions = sorted(
            {idx for ind in indicators for idx in ind.message_indexes}
            | {idx for esc in escalations for idx in esc.message_indexes}
        )
        detected_categories = sorted({ind.category for ind in indicators})
        privacy_cats = sorted(
            {f["category"] for f in privacy_summary.get("findings", [])}
        )

        elapsed_ms = round((time.perf_counter() - t0) * 1000, 3)

        return {
            # Phase 3 privacy fields preserved
            "line_count": privacy_summary["line_count"],
            "total_redactions": privacy_summary["total_redactions"],
            "categories_detected": privacy_summary["categories_detected"],
            "findings": privacy_summary["findings"],
            "masked_text": privacy_summary["masked_text"] if include_masked_text else None,
            "processing_ms": elapsed_ms,
            "limitations": privacy_summary["limitations"] + [GUIDANCE_SOURCE_NOTE],
            "phase_notice": (
                "Phase 4 Contextual Safety Intelligence active (deterministic MindGuard, ThreatGuard, "
                "PrivacyGuard, FraudGuard). Local LLM explanation will be connected in Phase 5."
            ),
            # Phase 4 safety assessment fields
            "assessment_level": level,
            "detected_categories": detected_categories,
            "indicators": [
                {
                    "category": ind.category,
                    "indicator_id": ind.indicator_id,
                    "severity": ind.severity,
                    "message_indexes": ind.message_indexes,
                    "explanation": ind.explanation,
                    "contextual_relationship": ind.contextual_relationship,
                    "context_type": ind.context_type,
                    "limitations": ind.limitations,
                }
                for ind in indicators
            ],
            "escalation_patterns": [
                {
                    "pattern_id": esc.pattern_id,
                    "description": esc.description,
                    "message_indexes": esc.message_indexes,
                    "severity": esc.severity,
                }
                for esc in escalations
            ],
            "privacy_exposure_categories": privacy_cats,
            "evidence_positions": evidence_positions,
            "uncertainty": uncertainty,
            "immediate_guidance": immediate_guidance,
            "recommended_actions": recommended_actions,
        }
    finally:
        messages.clear()
        del raw_text
