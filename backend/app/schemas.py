from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, Field, field_validator


INTENTION_STATUSES = (
    "created",
    "in_progress",
    "information_insufficient",
    "information_sufficient",
    "action_attempted",
    "completed_with_user_confirmation",
    "completed_with_verified_evidence",
    "abandoned",
)

REQUIREMENT_CATEGORIES = (
    "missing_step",
    "unanswered_question",
    "prerequisite",
    "unsupported_claim",
    "contradiction",
    "pending_action",
)


class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    database_connected: bool
    database_type: str = "SQLite WAL"
    ollama_connected: bool
    ollama_model: str
    available_models: list[str] = Field(default_factory=list)
    embedding_backend: str
    runtime_mode: str = "local"
    require_auth: bool = False


class ConversationCreate(BaseModel):
    title: str = Field(default="New Conversation", min_length=1, max_length=200)


class ConversationRename(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)


class ConversationPinUpdate(BaseModel):
    is_pinned: bool


class MessageEditRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=12000)


class MessageOut(BaseModel):
    id: int
    conversation_id: int
    role: str
    content: str
    capability_id: str | None = None
    metadata_json: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ConversationOut(BaseModel):
    id: int
    title: str
    is_pinned: bool = False
    created_at: datetime
    updated_at: datetime
    message_count: int = 0

    model_config = {"from_attributes": True}


class ConversationDetailOut(ConversationOut):
    messages: list[MessageOut] = Field(default_factory=list)


class ChatRequest(BaseModel):
    conversation_id: int | None = None
    message: str = Field(..., min_length=1, max_length=12000)
    capability_id: str | None = None
    intention_id: int | None = None
    model: str | None = None
    temperature: float = Field(default=0.3, ge=0.0, le=1.5)
    top_k_memory: int = Field(default=5, ge=1, le=20)
    provider: Literal["local", "cloud"] = "local"
    cloud_consent: bool = False
    include_local_memory: bool = False


class ProviderTestRequest(BaseModel):
    provider: Literal["local", "cloud"] = "local"


class ChatResponse(BaseModel):
    conversation_id: int
    user_message: MessageOut
    assistant_message: MessageOut
    capability_id: str
    capability_name: str
    retrieved_content_ids: list[int] = Field(default_factory=list)
    follow_up_questions: list[str] = Field(default_factory=list)


class ContentCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=250)
    text: str = Field(..., min_length=1, max_length=50000)
    source_url: str | None = Field(default=None, max_length=1000)
    platform: str = Field(default="Manual", min_length=1, max_length=64)
    user_purpose: str | None = Field(default=None, max_length=1000)
    intention_id: int | None = None

    @field_validator("source_url")
    @classmethod
    def validate_url(cls, v: str | None) -> str | None:
        if v is None or v.strip() == "":
            return None
        v = v.strip()
        if not (v.startswith("http://") or v.startswith("https://")):
            raise ValueError("source_url must start with http:// or https://")
        return v


class ContentOut(BaseModel):
    id: int
    title: str
    text: str
    source_url: str | None = None
    platform: str
    timestamp: datetime
    user_purpose: str | None = None
    intention_id: int | None = None
    concepts: list[str] = Field(default_factory=list)
    is_demo: bool = False
    created_at: datetime


class ContentSearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000)
    top_k: int = Field(default=5, ge=1, le=25)
    platform: str | None = None
    intention_id: int | None = None


class ContentSearchHit(BaseModel):
    content: ContentOut
    score: float


class RequirementCreate(BaseModel):
    description: str = Field(..., min_length=1, max_length=1000)
    category: Literal[
        "missing_step",
        "unanswered_question",
        "prerequisite",
        "unsupported_claim",
        "contradiction",
        "pending_action",
    ] = "missing_step"


class RequirementUpdate(BaseModel):
    status: Literal["unresolved", "resolved"]
    resolved_by_content_id: int | None = None


class RequirementOut(BaseModel):
    id: int
    intention_id: int
    description: str
    category: str
    status: str
    resolved_by_content_id: int | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class IntentionCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    goal: str = Field(..., min_length=1, max_length=4000)
    constraints: list[str] = Field(default_factory=list)
    initial_requirements: list[RequirementCreate] = Field(default_factory=list)


class IntentionUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    goal: str | None = Field(default=None, min_length=1, max_length=4000)
    constraints: list[str] | None = None
    status: Literal[
        "created",
        "in_progress",
        "information_insufficient",
        "information_sufficient",
        "action_attempted",
        "completed_with_user_confirmation",
        "completed_with_verified_evidence",
        "abandoned",
    ] | None = None
    progress: float | None = Field(default=None, ge=0.0, le=100.0)
    completion_evidence: str | None = Field(default=None, max_length=4000)


class OutcomeConfirmRequest(BaseModel):
    confirmed_by_user: bool = True
    completion_evidence: str | None = Field(default=None, max_length=4000)


class IntentionOut(BaseModel):
    id: int
    title: str
    goal: str
    constraints: list[str] = Field(default_factory=list)
    status: str
    progress: float
    completion_evidence: str | None = None
    is_demo: bool = False
    created_at: datetime
    updated_at: datetime
    requirements: list[RequirementOut] = Field(default_factory=list)
    linked_content_count: int = 0
    sufficiency_summary: dict[str, Any] = Field(default_factory=dict)


class DashboardStats(BaseModel):
    total_stored_content: int
    active_intentions: int
    completed_intentions: int
    abandoned_intentions: int
    pending_information_requirements: int
    repeated_concepts_detected: int
    retrieved_historical_solutions: int
    demo_items_count: int
    content_per_goal: list[dict[str, Any]]
    platform_breakdown: list[dict[str, Any]]
    status_breakdown: list[dict[str, Any]]


class GraphNode(BaseModel):
    id: str
    label: str
    type: str  # intention | content | concept | requirement
    status: str | None = None
    platform: str | None = None


class GraphEdge(BaseModel):
    source: str
    target: str
    relation: str


class KnowledgeGraphOut(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    stats: dict[str, int]


class CapabilityOut(BaseModel):
    id: str
    number: int
    name: str
    short_description: str
    suggested_prompt: str


class SettingsPayload(BaseModel):
    ollama_base_url: str
    default_model: str
    temperature: float = Field(default=0.3, ge=0.0, le=1.5)
    top_k_memory: int = Field(default=5, ge=1, le=20)
    external_api_enabled: bool = False
