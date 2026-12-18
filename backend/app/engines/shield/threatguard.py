"""SIM ThreatGuard: Explicit threats, digital blackmail, sextortion, and immediate safety risks."""

import re
from app.engines.shield.types import ParsedMessage, SafetyIndicator

THREATGUARD_PATTERNS: tuple[tuple[str, re.Pattern[str], str, str], ...] = (
    (
        "immediate_physical_danger",
        re.compile(
            r"(?i:\b(?:kill you|hurt you|harm you|attack you|coming to your (?:house|home|hostel|college|place)|waiting outside your (?:house|home|hostel|college)|break your)\b|\b(?:veetukku varuven|konnuduven|adippen|outside your house)\b|கொன்றுவேன்|அடிப்பேன்|வீட்டுக்கு வருவேன்)"
        ),
        "urgent",
        "Possible immediate physical threat or stalking indicator.",
    ),
    (
        "exposure_or_sextortion_threat",
        re.compile(
            r"(?i:\b(?:leak|expose|blackmail|sextortion|ruin your reputation)\b|(?:share|send|post|publish|upload|forward).{0,55}(?:photos|pictures|pics|videos|nudes|private chats|screenshots|family|friends|college)|photo leak|video leak|family kitta kaattuven|போட்டோவை லீக்|மிரட்டுகிறான்)"
        ),
        "high",
        "Threat or intimidation involving publishing private material or reputational harm.",
    ),
    (
        "coercive_demand",
        re.compile(
            r"(?i:\b(?:pay me|pay \d+|give me money|transfer money|send money|send \d+|or else|unless you|if you don'?t|more pics|more photos)\b|\b(?:panam anuppu|kasu kodu|illana)\b|பணம் அனுப்பு)"
        ),
        "high",
        "Coercive demand paired with implied or explicit consequences.",
    ),
    (
        "repeated_harassment",
        re.compile(
            r"(?i:\b(?:won'?t leave you alone|you can'?t block me|i will keep messaging|new account|fake account)\b|\b(?:vidamaatten|block pannalum)\b)"
        ),
        "moderate",
        "Persistent harassment or threat to evade blocking.",
    ),
)


def run_threatguard(messages: list[ParsedMessage]) -> list[SafetyIndicator]:
    indicators: list[SafetyIndicator] = []
    for ind_id, pattern, base_sev, explanation in THREATGUARD_PATTERNS:
        matched_idxs: list[int] = []
        all_quoted_or_hist = True
        for msg in messages:
            if pattern.search(msg.normalized_lower):
                matched_idxs.append(msg.index)
                if not msg.is_quoted and not msg.is_historical_or_hypothetical:
                    all_quoted_or_hist = False

        if not matched_idxs:
            continue

        ctx_type = "direct"
        sev = base_sev
        if all_quoted_or_hist:
            ctx_type = "quoted"
            # Never suppress urgent physical danger completely, but downgrade non-urgent quoted/historical
            if base_sev != "urgent":
                sev = "low"

        indicators.append(
            SafetyIndicator(
                category="threatguard",
                indicator_id=ind_id,
                severity=sev,
                message_indexes=matched_idxs,
                explanation=explanation,
                contextual_relationship=(
                    "Quoted/historical reference; verify whether this is an active threat."
                    if all_quoted_or_hist
                    else "Direct threat/coercion language detected."
                ),
                context_type=ctx_type,
            )
        )
    return indicators
