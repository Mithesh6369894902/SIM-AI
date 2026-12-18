export type ShieldAssessmentLevel =
  | "insufficient_context"
  | "no_clear_indicators_detected"
  | "potential_concern"
  | "elevated_concern"
  | "urgent_safety_concern";

export type ShieldLanguage = "en" | "ta" | "tanglish";

export type ShieldExplainAction =
  | "explain"
  | "next_steps"
  | "protect_privacy"
  | "simplify"
  | "patterns";

export interface ShieldStatus {
  available: boolean;
  mode: string;
  persistence_disabled: boolean;
  explain_available: boolean;
  max_input_chars: number;
  token_ttl_seconds: number;
  result_ttl_seconds: number;
}

export interface ShieldFinding {
  category: string;
  placeholder: string;
  count: number;
  line_numbers: number[];
  note: string;
}

export interface ShieldIndicator {
  category: string;
  indicator_id: string;
  severity: string;
  message_indexes: number[];
  explanation: string;
  contextual_relationship: string;
  context_type: string;
  limitations: string;
}

export interface ShieldEscalation {
  pattern_id: string;
  description: string;
  message_indexes: number[];
  severity: string;
}

export interface ShieldAnalyzeResult {
  line_count: number;
  total_redactions: number;
  categories_detected: string[];
  findings: ShieldFinding[];
  masked_text: string | null;
  processing_ms: number;
  limitations: string[];
  phase_notice: string;
  assessment_level: ShieldAssessmentLevel;
  detected_categories: string[];
  indicators: ShieldIndicator[];
  escalation_patterns: ShieldEscalation[];
  privacy_exposure_categories: string[];
  evidence_positions: number[];
  uncertainty: string[];
  immediate_guidance: string | null;
  recommended_actions: string[];
}

export interface ShieldExplainResult {
  supportive_opening: string;
  explanation: string;
  observed_patterns: string[];
  uncertainty: string;
  recommended_guidance_ids: string[];
  optional_clarification: string | null;
  language: ShieldLanguage;
  used_llm: boolean;
  fallback_used: boolean;
  fallback_reason: string | null;
  llm_latency_ms: number;
  tokens_per_sec: number;
  approved_guidance: { id: string; text: string }[];
}

export interface ShieldEphemeralState {
  draftInput: string;
  isProcessing: boolean;
  errorMessage: string | null;
  result: ShieldAnalyzeResult | null;
  explainLoading: boolean;
  explanation: ShieldExplainResult | null;
  explainError: string | null;
  explainLanguage: ShieldLanguage;
  expiresAtMs: number | null;
  remainingSeconds: number | null;
  backendAvailable: boolean;
  statusInfo: ShieldStatus | null;
  wipedBlank: boolean;
}
