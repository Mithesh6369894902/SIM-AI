"""SIM FraudGuard: Defensive analysis of social media scams, fake internships, and credential theft."""

import re
from app.engines.shield.types import ParsedMessage, SafetyIndicator

FRAUDGUARD_PATTERNS: tuple[tuple[str, re.Pattern[str], str, str], ...] = (
    (
        "advance_fee_or_registration_payment",
        re.compile(
            r"(?i:\b(?:registration fee|security deposit|processing fee|training fee|pay.*to confirm.*(?:internship|job|offer)|send.*upi.*(?:job|internship|prize|lottery))\b|\b(?:registration fees anuppu|deposit kattunga)\b)"
        ),
        "high",
        "Upfront payment or deposit requested for an internship, job, or prize.",
    ),
    (
        "credential_or_otp_harvesting",
        re.compile(
            r"(?i:\b(?:share (?:your )?(?:otp|password|pin|verification code)|verify your account by sending|send (?:me )?the code you received)\b|\b(?:otp sollunga|otp anuppu|code share pannu)\b)"
        ),
        "high",
        "Request for an OTP, password, or account verification code.",
    ),
    (
        "unrealistic_financial_promise",
        re.compile(
            r"(?i:\b(?:guaranteed (?:income|returns|profit)|double your money|earn \d+k daily|work from home.*no experience.*guaranteed)\b)"
        ),
        "moderate",
        "Unrealistic guaranteed earnings or investment claim.",
    ),
    (
        "artificial_urgency_or_impersonation",
        re.compile(
            r"(?i:\b(?:offer expires in \d+ (?:minutes|hours)|urgent.*hr department|official.*hr.*whatsapp|act immediately or lose)\b)"
        ),
        "moderate",
        "Artificial urgency or unverified official/HR impersonation framing.",
    ),
)


def run_fraudguard(messages: list[ParsedMessage]) -> list[SafetyIndicator]:
    indicators: list[SafetyIndicator] = []
    for ind_id, pattern, base_sev, explanation in FRAUDGUARD_PATTERNS:
        matched_idxs: list[int] = []
        non_direct = True
        for msg in messages:
            if pattern.search(msg.normalized_lower):
                matched_idxs.append(msg.index)
                if not msg.is_quoted and not msg.is_historical_or_hypothetical:
                    non_direct = False

        if not matched_idxs:
            continue

        sev = "low" if non_direct else base_sev
        ctx_type = "historical" if non_direct else "direct"
        indicators.append(
            SafetyIndicator(
                category="fraudguard",
                indicator_id=ind_id,
                severity=sev,
                message_indexes=matched_idxs,
                explanation=explanation,
                contextual_relationship=(
                    "Educational/historical discussion of scam patterns."
                    if non_direct
                    else "Potential social media fraud indicator; cannot independently verify sender identity."
                ),
                context_type=ctx_type,
            )
        )
    return indicators
