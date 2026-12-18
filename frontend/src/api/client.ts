import type {
  AppSettings,
  Capability,
  ContentSearchHit,
  Conversation,
  ConversationDetail,
  DashboardStats,
  HealthStatus,
  Intention,
  KnowledgeGraphData,
  ProviderId,
  ProviderStatus,
  ProviderTestResult,
  SavedContent,
} from "../types";
import { API_ORIGIN } from "../config/env";

const API_BASE = `${API_ORIGIN}/api`;

export const GOOGLE_AUTH_START_URL = `${API_BASE}/auth/google/start`;

function formatApiError(status: number, body: unknown): string {
  if (status === 502 || status === 503 || status === 504) {
    return "The server is starting. Please try again shortly.";
  }
  if (status === 429) {
    return "Too many attempts. Please wait a moment and try again.";
  }
  if (body && typeof body === "object" && "detail" in body) {
    const d = (body as { detail: unknown }).detail;
    if (typeof d === "string" && d.trim()) return d;
    if (Array.isArray(d) && d.length > 0) {
      const first = d[0] as { msg?: string };
      if (first?.msg) return String(first.msg).replace(/^Value error,\s*/i, "");
    }
  }
  if (status === 401) return "Your session has expired. Please sign in again.";
  if (status === 403) return "You do not have permission to perform this action.";
  return `Unable to complete request (${status}). Please try again.`;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_BASE}${path}`, {
      credentials: "include",
      cache: "no-store",
      headers: {
        ...(init?.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
        ...(init?.headers || {}),
      },
      ...init,
    });
  } catch {
    throw new Error("Unable to reach the server. Please check your connection and try again.");
  }
  if (!res.ok) {
    let parsed: unknown = null;
    try {
      parsed = await res.json();
    } catch {
      // non-JSON proxy or server error
    }
    throw new Error(formatApiError(res.status, parsed));
  }
  return res.json() as Promise<T>;
}

export interface AuthUser {
  id: number;
  email: string;
  display_name: string;
  daily_cloud_requests: number;
  daily_cloud_limit: number;
  created_at: string | null;
}

export interface AuthStatus {
  authenticated: boolean;
  require_auth: boolean;
  runtime_mode: string;
  user: AuthUser | null;
}

export const api = {
  getAuthMe: () => request<AuthStatus>("/auth/me"),
  getGoogleAuthStatus: () =>
    request<{ enabled: boolean; client_id_configured: boolean }>("/auth/google/status"),
  register: (email: string, password: string, display_name = "") =>
    request<{ user: AuthUser }>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, password, display_name }),
    }),
  login: (email: string, password: string) =>
    request<{ user: AuthUser }>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),
  logout: () => request<{ logged_out: boolean }>("/auth/logout", { method: "POST" }),
  logoutAll: () => request<{ logged_out_all: boolean }>("/auth/logout-all", { method: "POST" }),
  forgotPassword: (email: string) =>
    request<{ message: string }>("/auth/forgot-password", {
      method: "POST",
      body: JSON.stringify({ email }),
    }),
  resetPassword: (token: string, new_password: string) =>
    request<{ reset: boolean }>("/auth/reset-password", {
      method: "POST",
      body: JSON.stringify({ token, new_password }),
    }),
  updateProfile: (display_name: string) =>
    request<{ user: AuthUser }>("/auth/me", {
      method: "PATCH",
      body: JSON.stringify({ display_name }),
    }),
  deleteAccount: () => request<{ deleted: boolean }>("/auth/me", { method: "DELETE" }),
  exportUserData: () => request<Record<string, unknown>>("/auth/export"),

  getHealth: () => request<HealthStatus>("/health"),
  getCapabilities: () => request<Capability[]>("/capabilities"),
  getDashboard: () => request<DashboardStats>("/dashboard"),
  getKnowledgeGraph: () => request<KnowledgeGraphData>("/knowledge-graph"),
  loadDemo: () => request<Record<string, number>>("/demo/load", { method: "POST" }),
  clearDemo: () => request<Record<string, number>>("/demo/clear", { method: "POST" }),

  listConversations: (q?: string) =>
    request<Conversation[]>(`/conversations${q ? `?q=${encodeURIComponent(q)}` : ""}`),
  createConversation: (title = "New Conversation") =>
    request<Conversation>("/conversations", {
      method: "POST",
      body: JSON.stringify({ title }),
    }),
  getConversation: (id: number) => request<ConversationDetail>(`/conversations/${id}`),
  renameConversation: (id: number, title: string) =>
    request<Conversation>(`/conversations/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ title }),
    }),
  pinConversation: (id: number, is_pinned: boolean) =>
    request<Conversation>(`/conversations/${id}/pin`, {
      method: "PATCH",
      body: JSON.stringify({ is_pinned }),
    }),
  editMessage: (convId: number, msgId: number, content: string) =>
    request<ConversationDetail>(`/conversations/${convId}/messages/${msgId}`, {
      method: "PATCH",
      body: JSON.stringify({ content }),
    }),
  deleteConversation: (id: number) =>
    request<{ deleted: boolean }>(`/conversations/${id}`, { method: "DELETE" }),

  listContent: () => request<SavedContent[]>("/content"),
  createContent: (payload: {
    title: string;
    text: string;
    source_url?: string;
    platform: string;
    user_purpose?: string;
    intention_id?: number | null;
  }) =>
    request<{
      content: SavedContent;
      knowledge_delta: Record<string, string[]>;
      detected_debts: { category: string; description: string }[];
    }>("/content", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  updateContent: (
    id: number,
    payload: {
      title: string;
      text: string;
      source_url?: string;
      platform: string;
      user_purpose?: string;
      intention_id?: number | null;
    }
  ) =>
    request<SavedContent>(`/content/${id}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),
  uploadContent: (formData: FormData) =>
    request<{
      content: SavedContent;
      knowledge_delta: Record<string, string[]>;
      detected_debts: { category: string; description: string }[];
    }>("/content/upload", {
      method: "POST",
      body: formData,
    }),
  searchContent: (query: string, top_k = 5) =>
    request<ContentSearchHit[]>("/content/search", {
      method: "POST",
      body: JSON.stringify({ query, top_k }),
    }),
  deleteContent: (id: number) =>
    request<{ deleted: boolean }>(`/content/${id}`, { method: "DELETE" }),

  listIntentions: () => request<Intention[]>("/intentions"),
  createIntention: (payload: {
    title: string;
    goal: string;
    constraints: string[];
    initial_requirements: { description: string; category: string }[];
  }) =>
    request<Intention>("/intentions", {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  updateIntention: (
    id: number,
    payload: Partial<{
      title: string;
      goal: string;
      constraints: string[];
      status: string;
      progress: number;
      completion_evidence: string;
    }>
  ) =>
    request<Intention>(`/intentions/${id}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),
  confirmOutcome: (id: number, payload: { confirmed_by_user: boolean; completion_evidence?: string }) =>
    request<Intention>(`/intentions/${id}/confirm-outcome`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  addRequirement: (id: number, payload: { description: string; category: string }) =>
    request(`/intentions/${id}/requirements`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  updateRequirement: (intentionId: number, reqId: number, status: "unresolved" | "resolved") =>
    request(`/intentions/${intentionId}/requirements/${reqId}`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    }),
  deleteIntention: (id: number) =>
    request<{ deleted: boolean }>(`/intentions/${id}`, { method: "DELETE" }),

  getSettings: () => request<AppSettings>("/settings"),
  updateSettings: (payload: AppSettings) =>
    request<AppSettings>("/settings", {
      method: "PUT",
      body: JSON.stringify(payload),
    }),
  getProviderStatus: () => request<ProviderStatus>("/settings/providers"),
  testProviderConnection: (provider: ProviderId) =>
    request<ProviderTestResult>("/settings/providers/test", {
      method: "POST",
      body: JSON.stringify({ provider }),
    }),
};

export interface StreamCallbacks {
  onStage?: (stage: string) => void;
  onMeta?: (meta: {
    conversation_id: number;
    provider?: ProviderId;
    capability_id: string;
    capability_name: string;
    retrieved_content_ids: number[];
    follow_up_questions: string[];
  }) => void;
  onToken?: (token: string) => void;
  onDone?: () => void;
  onError?: (error: string, meta?: { fallback_available?: boolean; error_code?: string }) => void;
}

export async function streamChat(
  payload: {
    conversation_id: number | null;
    message: string;
    capability_id?: string | null;
    intention_id?: number | null;
    model?: string;
    temperature?: number;
    top_k_memory?: number;
    provider?: ProviderId;
    cloud_consent?: boolean;
    include_local_memory?: boolean;
  },
  callbacks: StreamCallbacks,
  signal?: AbortSignal
): Promise<void> {
  const res = await fetch(`${API_BASE}/chat/stream`, {
    method: "POST",
    credentials: "include",
    cache: "no-store",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
    signal,
  });

  if (!res.ok || !res.body) {
    let detail = `Streaming failed (${res.status})`;
    try {
      const err = await res.json();
      if (err?.detail) detail = String(err.detail);
    } catch {
      // ignore
    }
    throw new Error(detail);
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });

    const lines = buffer.split("\n\n");
    buffer = lines.pop() || "";

    for (const block of lines) {
      const dataLine = block
        .split("\n")
        .find((l) => l.startsWith("data: "));
      if (!dataLine) continue;
      const jsonStr = dataLine.slice(6).trim();
      if (!jsonStr) continue;
      try {
        const evt = JSON.parse(jsonStr);
        if (evt.type === "stage") callbacks.onStage?.(evt.stage || "");
        else if (evt.type === "meta") callbacks.onMeta?.(evt);
        else if (evt.type === "token") callbacks.onToken?.(evt.content || "");
        else if (evt.type === "error")
          callbacks.onError?.(evt.error || "Unknown error", {
            fallback_available: Boolean(evt.fallback_available),
            error_code: evt.error_code,
          });
        else if (evt.type === "done") callbacks.onDone?.();
      } catch {
        // ignore partial json
      }
    }
  }
}
