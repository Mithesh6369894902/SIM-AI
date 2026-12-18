export type PageId =
  | "chat"
  | "memory"
  | "intentions"
  | "graph"
  | "dashboard"
  | "capabilities"
  | "settings";

export interface HealthStatus {
  status: string;
  app_name: string;
  version: string;
  database_connected: boolean;
  database_type?: string;
  ollama_connected: boolean;
  ollama_model: string;
  available_models: string[];
  embedding_backend: string;
  runtime_mode?: string;
  require_auth?: boolean;
}

export interface Conversation {
  id: number;
  title: string;
  is_pinned: boolean;
  created_at: string;
  updated_at: string;
  message_count: number;
}

export interface Message {
  id: number;
  conversation_id: number;
  role: "user" | "assistant" | "system";
  content: string;
  capability_id?: string | null;
  metadata_json?: string | null;
  created_at: string;
}

export interface ConversationDetail extends Conversation {
  messages: Message[];
}

export interface SavedContent {
  id: number;
  title: string;
  text: string;
  source_url?: string | null;
  platform: string;
  timestamp: string;
  user_purpose?: string | null;
  intention_id?: number | null;
  concepts: string[];
  is_demo: boolean;
  created_at: string;
}

export interface ContentSearchHit {
  content: SavedContent;
  score: number;
}

export interface Requirement {
  id: number;
  intention_id: number;
  description: string;
  category: string;
  status: "unresolved" | "resolved";
  resolved_by_content_id?: number | null;
  created_at: string;
}

export interface Intention {
  id: number;
  title: string;
  goal: string;
  constraints: string[];
  status: string;
  progress: number;
  completion_evidence?: string | null;
  is_demo: boolean;
  created_at: string;
  updated_at: string;
  requirements: Requirement[];
  linked_content_count: number;
  sufficiency_summary: {
    is_sufficient: boolean;
    total_requirements: number;
    resolved_requirements: number;
    unresolved_requirements: number;
    linked_content_count: number;
    recommended_status: string;
    reason: string;
  };
}

export interface Capability {
  id: string;
  number: number;
  name: string;
  short_description: string;
  suggested_prompt: string;
}

export interface DashboardStats {
  total_stored_content: number;
  active_intentions: number;
  completed_intentions: number;
  abandoned_intentions: number;
  pending_information_requirements: number;
  repeated_concepts_detected: number;
  retrieved_historical_solutions: number;
  demo_items_count: number;
  content_per_goal: {
    intention_id: number;
    title: string;
    status: string;
    content_count: number;
    progress: number;
  }[];
  platform_breakdown: { platform: string; count: number }[];
  status_breakdown: { status: string; count: number }[];
}

export interface GraphNode {
  id: string;
  label: string;
  type: "intention" | "content" | "concept" | "requirement";
  status?: string | null;
  platform?: string | null;
}

export interface GraphEdge {
  source: string;
  target: string;
  relation: string;
}

export interface KnowledgeGraphData {
  nodes: GraphNode[];
  edges: GraphEdge[];
  stats: Record<string, number>;
}

export interface AppSettings {
  ollama_base_url: string;
  default_model: string;
  temperature: number;
  top_k_memory: number;
  external_api_enabled: boolean;
}

export type ProviderId = "local" | "cloud";

export interface ProviderStatus {
  gemini_configured: boolean;
  gemini_model: string;
  gemini_timeout_seconds: number;
  cloud_enabled: boolean;
  default_provider: ProviderId;
  ollama_model: string;
  shield_local_only: boolean;
  ollama_connected: boolean;
  ollama_available_models: string[];
  ollama_error: string | null;
  privacy_disclosure: string;
}

export interface ProviderTestResult {
  provider: ProviderId;
  connected: boolean;
  model: string;
  configured?: boolean;
  available_models?: string[];
  error: string | null;
  latency_ms: number;
}
