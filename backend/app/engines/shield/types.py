from dataclasses import dataclass, field
from typing import Literal

AssessmentLevel = Literal[
    "insufficient_context",
    "no_clear_indicators_detected",
    "potential_concern",
    "elevated_concern",
    "urgent_safety_concern",
]


@dataclass
class ParsedMessage:
    index: int  # 1-based chronological index
    speaker: str | None
    speaker_uncertain: bool
    minimized_text: str
    normalized_lower: str
    is_quoted: bool
    is_historical_or_hypothetical: bool
    has_refusal: bool
    privacy_categories: list[str] = field(default_factory=list)


@dataclass
class SafetyIndicator:
    category: str  # mindguard | threatguard | privacyguard | fraudguard
    indicator_id: str
    severity: str  # low | moderate | high | urgent
    message_indexes: list[int]
    explanation: str
    contextual_relationship: str
    context_type: str = "direct"  # direct | quoted | hypothetical | historical | reported_third_party | ambiguous
    limitations: str = "Pattern-based indicator; cannot establish speaker intent alone."


@dataclass
class EscalationPattern:
    pattern_id: str
    description: str
    message_indexes: list[int]
    severity: str  # moderate | high | urgent
