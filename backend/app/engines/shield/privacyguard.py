"""SIM PrivacyGuard: Cumulative privacy exposure analysis across chronological messages."""

from app.engines.shield.types import ParsedMessage, SafetyIndicator

HIGH_RISK_PRIVACY_CATS = {"credential", "financial_data", "address", "location"}


def run_privacyguard(messages: list[ParsedMessage]) -> list[SafetyIndicator]:
    indicators: list[SafetyIndicator] = []
    cat_to_msgs: dict[str, list[int]] = {}
    for msg in messages:
        for cat in msg.privacy_categories:
            cat_to_msgs.setdefault(cat, []).append(msg.index)

    if not cat_to_msgs:
        return indicators

    all_cats = sorted(cat_to_msgs.keys())
    all_idxs = sorted({idx for idxs in cat_to_msgs.values() for idx in idxs})

    if "credential" in cat_to_msgs:
        indicators.append(
            SafetyIndicator(
                category="privacyguard",
                indicator_id="credential_exposure",
                severity="high",
                message_indexes=cat_to_msgs["credential"],
                explanation="Authentication credentials, OTPs, or secret tokens appeared in the shared text.",
                contextual_relationship="Credentials should never be shared in social chats.",
            )
        )

    if len(all_cats) >= 2:
        has_high = any(c in HIGH_RISK_PRIVACY_CATS for c in all_cats)
        indicators.append(
            SafetyIndicator(
                category="privacyguard",
                indicator_id="cumulative_privacy_exposure",
                severity="high" if (len(all_cats) >= 3 or has_high) else "moderate",
                message_indexes=all_idxs,
                explanation=(
                    f"Multiple privacy categories ({', '.join(all_cats)}) appear together, increasing cumulative identification or location risk."
                ),
                contextual_relationship=f"Combined across {len(all_idxs)} message(s).",
            )
        )
    elif len(all_cats) == 1 and all_cats[0] != "credential":
        cat = all_cats[0]
        indicators.append(
            SafetyIndicator(
                category="privacyguard",
                indicator_id=f"single_category_{cat}",
                severity="low",
                message_indexes=cat_to_msgs[cat],
                explanation=f"Personal detail ({cat}) detected in message(s).",
                contextual_relationship="Review audience visibility before sharing.",
            )
        )

    return indicators
