from typing import Literal
from pydantic import BaseModel, Field

AssessmentLevel = Literal[
    "insufficient_context",
    "no_clear_indicators_detected",
    "potential_concern",
    "elevated_concern",
    "urgent_safety_concern",
]


class ShieldStatusResponse(BaseModel):
    available: bool = True
    mode: str = "hybrid_deterministic_plus_local_llm"
    persistence_disabled: bool = True
    explain_available: bool = True
    max_input_chars: int = 20000
    token_ttl_seconds: int = 300
    result_ttl_seconds: int = 120


class ShieldTokenResponse(BaseModel):
    token: str
    ttl_seconds: int


class ShieldAnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=20000)
    include_masked_text: bool = True


class ShieldFindingSummary(BaseModel):
    category: str
    placeholder: str
    count: int
    line_numbers: list[int] = Field(default_factory=list)
    note: str


class ShieldIndicatorOut(BaseModel):
    category: str
    indicator_id: str
    severity: str
    message_indexes: list[int] = Field(default_factory=list)
    explanation: str
    contextual_relationship: str
    context_type: str = "direct"
    limitations: str


class ShieldEscalationOut(BaseModel):
    pattern_id: str
    description: str
    message_indexes: list[int] = Field(default_factory=list)
    severity: str


class ShieldAnalyzeResponse(BaseModel):
    line_count: int
    total_redactions: int
    categories_detected: list[str] = Field(default_factory=list)
    findings: list[ShieldFindingSummary] = Field(default_factory=list)
    masked_text: str | None = None
    processing_ms: float
    limitations: list[str] = Field(default_factory=list)
    phase_notice: str
    assessment_level: AssessmentLevel
    detected_categories: list[str] = Field(default_factory=list)
    indicators: list[ShieldIndicatorOut] = Field(default_factory=list)
    escalation_patterns: list[ShieldEscalationOut] = Field(default_factory=list)
    privacy_exposure_categories: list[str] = Field(default_factory=list)
    evidence_positions: list[int] = Field(default_factory=list)
    uncertainty: list[str] = Field(default_factory=list)
    immediate_guidance: str | None = None
    recommended_actions: list[str] = Field(default_factory=list)


class ShieldGuidanceItem(BaseModel):
    id: str
    text: str


class ShieldExplainResponse(BaseModel):
    supportive_opening: str
    explanation: str
    observed_patterns: list[str] = Field(default_factory=list)
    uncertainty: str
    recommended_guidance_ids: list[str] = Field(default_factory=list)
    optional_clarification: str | None = None
    language: Literal["en", "ta", "tanglish"]
    used_llm: bool
    fallback_used: bool
    fallback_reason: str | None = None
    llm_latency_ms: float
    tokens_per_sec: float
    approved_guidance: list[ShieldGuidanceItem] = Field(default_factory=list)


class ShieldPdfExtractResponse(BaseModel):
    page_count: int
    extracted_text: str
    is_scanned_or_empty: bool
    truncated: bool
    limitation: str


class ShieldImageInspectResponse(BaseModel):
    width: int
    height: int
    format: str
    has_gps_metadata: bool
    has_device_metadata: bool
    has_timestamp_metadata: bool
    has_software_metadata: bool
    metadata_warnings: list[str] = Field(default_factory=list)
    cleaned_image_data_url: str | None = None
