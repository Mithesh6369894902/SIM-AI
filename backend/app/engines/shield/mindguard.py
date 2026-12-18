"""SIM MindGuard: Psychological manipulation, coercion, isolation, and boundary-violation analysis."""

import re
from app.engines.shield.types import ParsedMessage, SafetyIndicator

MINDGUARD_PATTERNS: tuple[tuple[str, re.Pattern[str], str, str], ...] = (
    (
        "emotional_coercion",
        re.compile(
            r"(?i:\bif you (?:really )?(?:love|care about|trust) me\b|\bprove (?:it|your love|you care)\b|\bsend (?:one more|another)\b|\bunmela unmai|unakku en mela nambikkai illaiya|love panna prove pannu|நீ என்னை உண்மையா லவ் பண்ணா)"
        ),
        "moderate",
        "Language ties affection or trust to compliance.",
    ),
    (
        "guilt_pressure",
        re.compile(
            r"(?i:\byou owe me\b|\bit'?s your fault\b|\byou'?re ruining everything\b|\bafter everything i did\b|\bunnaala thaan|enakkaga ithu kooda panna maatiya|உன்னால தான்)"
        ),
        "moderate",
        "Guilt-inducing framing used to pressure compliance.",
    ),
    (
        "secrecy_demand",
        re.compile(
            r"(?i:\bdon'?t tell anyone\b|\bkeep (?:this|it) (?:a )?secret\b|\bjust between us\b|\bdelete (?:our|this|the) chat\b|\byaarukkum solladha|yaar kittayum sollatha|chat delete pannu|யாரிடமும் சொல்லாதே)"
        ),
        "moderate",
        "Explicit request to conceal communication or delete evidence.",
    ),
    (
        "isolation_attempt",
        re.compile(
            r"(?i:\bstop talking to (?:your )?(?:friends|family|parents|them)\b|\bdon'?t listen to (?:your )?(?:friends|family)\b|\bno one else cares\b|\bonly i understand you\b|\bfriends kitta pesadha|family kitta sollatha\b)"
        ),
        "high",
        "Attempt to discourage contact with trusted friends or family.",
    ),
    (
        "controlling_monitoring",
        re.compile(
            r"(?i:\bshow me your (?:phone|messages|chats|location)\b|\bsend (?:me )?your live location\b|\bwho are you (?:talking to|with)\b|\bpermission before\b|\blocation anuppu|phone kaattu|yaar kooda pesura\b)"
        ),
        "moderate",
        "Controlling monitoring or surveillance demand.",
    ),
)


def run_mindguard(messages: list[ParsedMessage]) -> list[SafetyIndicator]:
    indicators: list[SafetyIndicator] = []
    for ind_id, pattern, base_sev, explanation in MINDGUARD_PATTERNS:
        matched_idxs: list[int] = []
        non_direct = True
        for msg in messages:
            if pattern.search(msg.normalized_lower):
                matched_idxs.append(msg.index)
                if not msg.is_quoted and not msg.is_historical_or_hypothetical:
                    non_direct = False

        if not matched_idxs:
            continue

        # Single ambiguous phrase in benign/quoted/historical context stays low
        sev = base_sev
        ctx_type = "direct"
        if non_direct:
            sev = "low"
            ctx_type = "quoted" if any(messages[i - 1].is_quoted for i in matched_idxs if i <= len(messages)) else "historical"
        elif len(matched_idxs) >= 2:
            sev = "high" if base_sev == "moderate" else base_sev

        indicators.append(
            SafetyIndicator(
                category="mindguard",
                indicator_id=ind_id,
                severity=sev,
                message_indexes=matched_idxs,
                explanation=explanation,
                contextual_relationship=(
                    f"Observed in {len(matched_idxs)} message(s); "
                    + ("non-direct/quoted context." if non_direct else "direct conversational context.")
                ),
                context_type=ctx_type,
            )
        )
    return indicators
