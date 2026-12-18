"""Conversation Escalation Engine: temporal & contextual relationships across ordered messages."""

from app.engines.shield.types import EscalationPattern, ParsedMessage, SafetyIndicator


def analyze_escalations(
    messages: list[ParsedMessage],
    indicators: list[SafetyIndicator],
) -> list[EscalationPattern]:
    patterns: list[EscalationPattern] = []
    refusal_idxs = [m.index for m in messages if m.has_refusal]

    mind_idxs = sorted({i for ind in indicators if ind.category == "mindguard" and ind.severity != "low" for i in ind.message_indexes})
    threat_idxs = sorted({i for ind in indicators if ind.category == "threatguard" and ind.severity != "low" for i in ind.message_indexes})

    # 1. Refusal followed by continued pressure or threat
    if refusal_idxs:
        first_refusal = refusal_idxs[0]
        later_pressure = [i for i in (mind_idxs + threat_idxs) if i > first_refusal]
        if later_pressure:
            patterns.append(
                EscalationPattern(
                    pattern_id="pressure_after_refusal",
                    description="An explicit refusal appears before continued pressure or coercive language.",
                    message_indexes=sorted({first_refusal, *later_pressure}),
                    severity="high",
                )
            )

    # 2. Exposure threat + coercive demand
    ind_ids = {ind.indicator_id: ind for ind in indicators}
    if "exposure_or_sextortion_threat" in ind_ids and "coercive_demand" in ind_ids:
        e_ind = ind_ids["exposure_or_sextortion_threat"]
        c_ind = ind_ids["coercive_demand"]
        if e_ind.severity != "low" or c_ind.severity != "low":
            comb = sorted(set(e_ind.message_indexes) | set(c_ind.message_indexes))
            patterns.append(
                EscalationPattern(
                    pattern_id="blackmail_threat_with_demand",
                    description="Exposure/reputational threat appears alongside a financial or material demand.",
                    message_indexes=comb,
                    severity="urgent",
                )
            )

    # 3. Secrecy + isolation or emotional coercion
    if "secrecy_demand" in ind_ids and ("isolation_attempt" in ind_ids or "emotional_coercion" in ind_ids):
        sec_ind = ind_ids["secrecy_demand"]
        other_ind = ind_ids.get("isolation_attempt") or ind_ids["emotional_coercion"]
        if sec_ind.severity != "low" or other_ind.severity != "low":
            comb = sorted(set(sec_ind.message_indexes) | set(other_ind.message_indexes))
            patterns.append(
                EscalationPattern(
                    pattern_id="secrecy_with_control_or_isolation",
                    description="Secrecy demand combined with emotional coercion or isolation language.",
                    message_indexes=comb,
                    severity="high",
                )
            )

    # 4. Secrecy + exposure/sextortion threat
    if "secrecy_demand" in ind_ids and "exposure_or_sextortion_threat" in ind_ids:
        sec_ind = ind_ids["secrecy_demand"]
        exp_ind = ind_ids["exposure_or_sextortion_threat"]
        if exp_ind.severity != "low":
            comb = sorted(set(sec_ind.message_indexes) | set(exp_ind.message_indexes))
            patterns.append(
                EscalationPattern(
                    pattern_id="secrecy_with_exposure_threat",
                    description="Secrecy demand paired with an exposure or leak threat.",
                    message_indexes=comb,
                    severity="urgent",
                )
            )

    return patterns
