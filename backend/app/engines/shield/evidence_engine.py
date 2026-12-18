"""Evidence & Explainability Engine: deduplicates overlapping indicators and builds sanitized evidence."""

from app.engines.shield.types import SafetyIndicator


def deduplicate_indicators(indicators: list[SafetyIndicator]) -> list[SafetyIndicator]:
    seen: dict[tuple[str, str], SafetyIndicator] = {}
    sev_rank = {"low": 1, "moderate": 2, "high": 3, "urgent": 4}
    for ind in indicators:
        key = (ind.category, ind.indicator_id)
        if key not in seen:
            seen[key] = ind
        else:
            existing = seen[key]
            existing.message_indexes = sorted(set(existing.message_indexes) | set(ind.message_indexes))
            if sev_rank.get(ind.severity, 0) > sev_rank.get(existing.severity, 0):
                existing.severity = ind.severity
    return list(seen.values())
