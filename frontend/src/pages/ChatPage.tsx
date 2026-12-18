import { useEffect, useRef, useState } from "react";
import {
  AlertTriangle,
  ArrowDown,
  ArrowUp,
  Bookmark,
  Check,
  ChevronDown,
  Cloud,
  Copy,
  Cpu,
  FileText,
  GitCompare,
  Layers,
  MessageCircleQuestion,
  Paperclip,
  Pencil,
  RefreshCw,
  RotateCcw,
  Shield,
  ShieldAlert,
  Square,
  X,
} from "lucide-react";
import { api, streamChat } from "../api/client";
import { AssistantAvatar } from "../components/AssistantAvatar";
import { MarkdownRenderer } from "../components/MarkdownRenderer";
import type {
  Capability,
  ConversationDetail,
  HealthStatus,
  Message,
  ProviderId,
  ProviderStatus,
} from "../types";

interface ChatPageProps {
  conversation: ConversationDetail | null;
  capabilities: Capability[];
  health: HealthStatus | null;
  onConversationUpdated: (convId: number) => void;
  onOpenShield: () => void;
  preselectedCapabilityId?: string | null;
  prefillPrompt?: string | null;
  onClearPrefill?: () => void;
}

const SUGGESTIONS: {
  label: string;
  icon: React.ComponentType<{ className?: string }>;
  capabilityId?: string;
  prompt?: string;
  isShield?: boolean;
}[] = [
  {
    label: "Find something I saved.",
    icon: Bookmark,
    capabilityId: "lost_content_retrieval",
    prompt: "Find that saved post about Python or local databases in my memory.",
  },
  {
    label: "Compare different opinions.",
    icon: GitCompare,
    capabilityId: "contradictory_advice_reasoning",
    prompt: "Compare the conflicting advice in my saved posts and explain the trade-offs.",
  },
  {
    label: "Understand a conversation.",
    icon: MessageCircleQuestion,
    capabilityId: "misunderstood_message_clarification",
    prompt: "Help me clarify an ambiguous social media message and suggest safe follow-up questions.",
  },
  {
    label: "Organize my learning.",
    icon: Layers,
    capabilityId: "unfinished_learning_reconstruction",
    prompt: "Reconstruct a structured learning roadmap from my saved study notes.",
  },
  {
    label: "Check a suspicious message.",
    icon: ShieldAlert,
    isShield: true,
  },
  {
    label: "Open SIM Shield.",
    icon: Shield,
    isShield: true,
  },
];

function getTimeGreeting(): string {
  const hr = new Date().getHours();
  if (hr < 12) return "Good morning";
  if (hr < 17) return "Good afternoon";
  return "Good evening";
}

export function ChatPage({
  conversation,
  capabilities,
  health,
  onConversationUpdated,
  onOpenShield,
  preselectedCapabilityId,
  prefillPrompt,
  onClearPrefill,
}: ChatPageProps) {
  const [input, setInput] = useState("");
  const [selectedCapability, setSelectedCapability] = useState<string>("");
  const [pendingFile, setPendingFile] = useState<File | null>(null);
  const [isStreaming, setIsStreaming] = useState(false);
  const [stageLabel, setStageLabel] = useState<string | null>(null);
  const [streamingText, setStreamingText] = useState("");
  const [streamingMeta, setStreamingMeta] = useState<{
    capability_name: string;
    retrieved_content_ids: number[];
    follow_up_questions: string[];
  } | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [lastFailedPrompt, setLastFailedPrompt] = useState<string | null>(null);
  const [copiedMsgId, setCopiedMsgId] = useState<number | null>(null);
  const [uploadNotice, setUploadNotice] = useState<string | null>(null);
  const [editingMsgId, setEditingMsgId] = useState<number | null>(null);
  const [editingMsgText, setEditingMsgText] = useState("");
  const [showScrollBtn, setShowScrollBtn] = useState(false);

  const [selectedProvider, setSelectedProvider] = useState<ProviderId>("local");
  const [providerStatus, setProviderStatus] = useState<ProviderStatus | null>(null);
  const [providerMenuOpen, setProviderMenuOpen] = useState(false);
  const [cloudConsentApproved, setCloudConsentApproved] = useState(false);
  const [showCloudConsentModal, setShowCloudConsentModal] = useState(false);
  const [fallbackAvailable, setFallbackAvailable] = useState(false);

  const abortRef = useRef<AbortController | null>(null);
  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const textareaRef = useRef<HTMLTextAreaElement | null>(null);
  const scrollContainerRef = useRef<HTMLDivElement | null>(null);
  const bottomRef = useRef<HTMLDivElement | null>(null);
  const userScrolledUpRef = useRef(false);
  const providerMenuRef = useRef<HTMLDivElement | null>(null);

  const displayName = (typeof window !== "undefined" && localStorage.getItem("sim_display_name")?.trim()) || "";

  useEffect(() => {
    if (preselectedCapabilityId) setSelectedCapability(preselectedCapabilityId);
    if (prefillPrompt) {
      setInput(prefillPrompt);
      textareaRef.current?.focus();
    }
    if (preselectedCapabilityId || prefillPrompt) onClearPrefill?.();
  }, [preselectedCapabilityId, prefillPrompt, onClearPrefill]);

  useEffect(() => {
    if (!userScrolledUpRef.current) {
      bottomRef.current?.scrollIntoView({ behavior: "smooth" });
    }
  }, [conversation?.messages.length, streamingText]);

  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 180)}px`;
  }, [input]);

  useEffect(() => {
    api
      .getProviderStatus()
      .then((ps) => {
        setProviderStatus(ps);
        if (ps.default_provider === "cloud" && ps.cloud_enabled && ps.gemini_configured) {
          setSelectedProvider("cloud");
        }
      })
      .catch(() => {});
    return () => {
      abortRef.current?.abort();
    };
  }, []);

  useEffect(() => {
    const onDocClick = (e: MouseEvent) => {
      if (providerMenuRef.current && !providerMenuRef.current.contains(e.target as Node)) {
        setProviderMenuOpen(false);
      }
    };
    document.addEventListener("mousedown", onDocClick);
    return () => document.removeEventListener("mousedown", onDocClick);
  }, []);

  const handleScroll = () => {
    const el = scrollContainerRef.current;
    if (!el) return;
    const distFromBottom = el.scrollHeight - el.scrollTop - el.clientHeight;
    const scrolledUp = distFromBottom > 80;
    userScrolledUpRef.current = scrolledUp;
    setShowScrollBtn(scrolledUp);
  };

  const scrollToBottom = () => {
    userScrolledUpRef.current = false;
    setShowScrollBtn(false);
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  const messages = conversation?.messages || [];

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (fileInputRef.current) fileInputRef.current.value = "";
    if (!file) return;
    setErrorMsg(null);
    const ext = file.name.slice(file.name.lastIndexOf(".")).toLowerCase();
    if (![".txt", ".md", ".pdf"].includes(ext)) {
      setErrorMsg("Unsupported file type. Allowed: .txt, .md, .pdf.");
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      setErrorMsg("File exceeds the 5 MB limit.");
      return;
    }
    setPendingFile(file);
  };

  const sendMessage = async (
    textOverride?: string,
    convOverride?: number | null,
    providerOverride?: ProviderId
  ) => {
    const prompt = (textOverride ?? input).trim();
    if ((!prompt && !pendingFile) || isStreaming) return;

    const activeProvider = providerOverride ?? selectedProvider;
    if (activeProvider === "cloud" && !cloudConsentApproved) {
      setShowCloudConsentModal(true);
      return;
    }

    setErrorMsg(null);
    setLastFailedPrompt(null);
    setFallbackAvailable(false);
    setUploadNotice(null);
    userScrolledUpRef.current = false;

    if (pendingFile) {
      setStageLabel("Reading supplied content");
      const fd = new FormData();
      fd.append("file", pendingFile);
      fd.append("platform", "Chat Upload");
      try {
        const res = await api.uploadContent(fd);
        setUploadNotice(
          `Saved "${res.content.title}" to Saved Content (${res.knowledge_delta.new_concepts.length} new concepts).`
        );
        setPendingFile(null);
      } catch (err) {
        setStageLabel(null);
        setErrorMsg((err as Error).message || "File upload failed.");
        return;
      }
      if (!prompt) {
        setStageLabel(null);
        return;
      }
    }

    if (!textOverride) setInput("");
    setIsStreaming(true);
    setStageLabel("Analyzing context");
    setStreamingText("");
    setStreamingMeta(null);

    const controller = new AbortController();
    abortRef.current = controller;

    let activeConvId = convOverride !== undefined ? convOverride : (conversation?.id ?? null);

    try {
      await streamChat(
        {
          conversation_id: activeConvId,
          message: prompt,
          capability_id: selectedCapability || null,
          provider: activeProvider,
          cloud_consent: activeProvider === "cloud" ? cloudConsentApproved : false,
          include_local_memory: false,
        },
        {
          onStage: (st) => setStageLabel(st),
          onMeta: (meta) => {
            activeConvId = meta.conversation_id;
            setStreamingMeta({
              capability_name: meta.capability_name,
              retrieved_content_ids: meta.retrieved_content_ids,
              follow_up_questions: meta.follow_up_questions,
            });
          },
          onToken: (token) => {
            setStageLabel(null);
            setStreamingText((prev) => prev + token);
          },
          onError: (err, errMeta) => {
            setErrorMsg(err);
            setLastFailedPrompt(prompt);
            setFallbackAvailable(Boolean(errMeta?.fallback_available) || activeProvider === "cloud");
          },
          onDone: () => {
            if (activeConvId) onConversationUpdated(activeConvId);
          },
        },
        controller.signal
      );
    } catch (err) {
      if ((err as Error).name !== "AbortError") {
        setErrorMsg((err as Error).message || "Failed to connect to SIM AI backend.");
        setLastFailedPrompt(prompt);
      }
    } finally {
      setIsStreaming(false);
      setStageLabel(null);
      setStreamingText("");
      abortRef.current = null;
    }
  };

  const handleStop = () => {
    abortRef.current?.abort();
    setIsStreaming(false);
    setStageLabel(null);
  };

  const handleRegenerate = () => {
    const lastUser = [...messages].reverse().find((m) => m.role === "user");
    if (lastUser) sendMessage(lastUser.content);
  };

  const handleSaveEditMessage = async (msg: Message) => {
    if (!conversation || !editingMsgText.trim()) return;
    const updated = await api.editMessage(conversation.id, msg.id, editingMsgText.trim());
    setEditingMsgId(null);
    setEditingMsgText("");
    onConversationUpdated(updated.id);
    await sendMessage(editingMsgText.trim(), updated.id);
  };

  const copyMessage = async (id: number, text: string) => {
    await navigator.clipboard.writeText(text);
    setCopiedMsgId(id);
    setTimeout(() => setCopiedMsgId(null), 1600);
  };

  const lastAssistantMeta = (() => {
    const lastAssistant = [...messages].reverse().find((m) => m.role === "assistant");
    if (!lastAssistant?.metadata_json) return null;
    try {
      return JSON.parse(lastAssistant.metadata_json) as {
        capability_name?: string;
        follow_up_questions?: string[];
      };
    } catch {
      return null;
    }
  })();

  const isWelcome = messages.length === 0 && !isStreaming;

  const composerElement = (
    <div className="w-full max-w-[780px] mx-auto">
      <div className="rounded-[20px] border border-[var(--border)] focus-within:border-[#8B5CF6] bg-[var(--surface)] shadow-[0_2px_12px_rgba(28,25,37,0.05)] dark:shadow-none px-4 pt-3.5 pb-2.5 transition-colors duration-150">
        {pendingFile && (
          <div className="flex items-center justify-between gap-2 px-3 py-1.5 mb-2 rounded-lg bg-[var(--lavender-muted)] border border-[var(--border)] text-xs">
            <div className="flex items-center gap-2 truncate text-[var(--text-primary)]">
              <FileText className="w-3.5 h-3.5 text-[#6D28D9] dark:text-[#A78BFA] shrink-0" />
              <span className="truncate font-medium">{pendingFile.name}</span>
              <span className="text-[var(--text-muted)]">({Math.round(pendingFile.size / 1024)} KB)</span>
            </div>
            <button
              type="button"
              onClick={() => setPendingFile(null)}
              aria-label="Remove attachment"
              className="text-[var(--text-muted)] hover:text-[#C62828]"
            >
              <X className="w-3.5 h-3.5" />
            </button>
          </div>
        )}

        <textarea
          ref={textareaRef}
          rows={isWelcome ? 2 : 1}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              sendMessage();
            }
          }}
          placeholder="Ask SIM anything..."
          aria-label="Message input"
          className="w-full resize-none bg-transparent text-[15px] text-[var(--text-primary)] placeholder:text-[var(--text-muted)] focus:outline-none max-h-44 leading-relaxed"
        />

        <div className="flex flex-wrap items-center justify-between gap-2 pt-2 mt-1 border-t border-[var(--border)]/60">
          {/* Left Toolbar: Attachment, Capability, Goal */}
          <div className="flex flex-wrap items-center gap-1.5">
            <input
              ref={fileInputRef}
              type="file"
              accept=".txt,.md,.pdf"
              className="hidden"
              onChange={handleFileSelect}
            />
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              title="Attach .txt, .md, or .pdf (max 5 MB)"
              aria-label="Attach file"
              className="p-1.5 rounded-lg text-[var(--text-secondary)] hover:text-[#6D28D9] dark:hover:text-[#C4B5FD] hover:bg-[var(--surface-hover)] transition-colors"
            >
              <Paperclip className="w-4 h-4" />
            </button>

            <select
              aria-label="Select capability"
              value={selectedCapability}
              onChange={(e) => setSelectedCapability(e.target.value)}
              className="text-xs px-2 py-1 rounded-lg bg-transparent hover:bg-[var(--surface-hover)] text-[var(--text-secondary)] focus:outline-none focus:text-[var(--text-primary)] max-w-[165px] truncate cursor-pointer"
            >
              <option value="">Auto capability</option>
              {capabilities.map((c) => (
                <option key={c.id} value={c.id}>
                  #{c.number} {c.name}
                </option>
              ))}
            </select>
          </div>

          {/* Right Toolbar: Compact Provider Dropdown + Send/Stop */}
          <div className="flex items-center gap-2">
            <div ref={providerMenuRef} className="relative">
              <button
                type="button"
                data-testid="provider-selector-btn"
                onClick={() => setProviderMenuOpen((o) => !o)}
                aria-haspopup="listbox"
                aria-expanded={providerMenuOpen}
                title={
                  selectedProvider === "cloud"
                    ? `Google Gemini (${providerStatus?.gemini_model || "gemini-3.1-flash-lite"})`
                    : `Local Ollama (${providerStatus?.ollama_model || health?.ollama_model || "qwen2.5:3b"})`
                }
                className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs font-medium text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-[var(--surface-hover)] transition-colors"
              >
                {selectedProvider === "cloud" ? (
                  <Cloud className="w-3.5 h-3.5 text-[#6D28D9] dark:text-[#A78BFA]" />
                ) : (
                  <Cpu className="w-3.5 h-3.5 text-[#6D28D9] dark:text-[#A78BFA]" />
                )}
                <span>{selectedProvider === "cloud" ? "SIM Cloud" : "SIM Local"}</span>
                <ChevronDown className="w-3 h-3 opacity-70" />
              </button>

              {providerMenuOpen && (
                <div
                  role="listbox"
                  className="absolute right-0 bottom-full mb-1.5 w-60 rounded-xl border border-[var(--border)] bg-[var(--surface)] shadow-lg p-1.5 z-30 space-y-0.5"
                >
                  <button
                    type="button"
                    data-testid="provider-local-btn"
                    onClick={() => {
                      setSelectedProvider("local");
                      setProviderMenuOpen(false);
                    }}
                    className={`w-full text-left px-2.5 py-2 rounded-lg transition-colors ${
                      selectedProvider === "local"
                        ? "bg-[var(--lavender)] text-[#5B21B6] dark:text-[#C4B5FD]"
                        : "hover:bg-[var(--surface-hover)] text-[var(--text-primary)]"
                    }`}
                  >
                    <div className="flex items-center justify-between text-xs font-medium">
                      <span>SIM Local</span>
                      <span className="text-[10px] text-[var(--text-muted)]">
                        {health?.ollama_connected ? "Ready" : "Offline"}
                      </span>
                    </div>
                    <div className="text-[11px] text-[var(--text-secondary)]">
                      On-device assistance · {providerStatus?.ollama_model || "qwen2.5:3b"}
                    </div>
                  </button>

                  <button
                    type="button"
                    data-testid="provider-cloud-btn"
                    onClick={() => {
                      setProviderMenuOpen(false);
                      if (!cloudConsentApproved) {
                        setShowCloudConsentModal(true);
                      } else {
                        setSelectedProvider("cloud");
                      }
                    }}
                    className={`w-full text-left px-2.5 py-2 rounded-lg transition-colors ${
                      selectedProvider === "cloud"
                        ? "bg-[var(--lavender)] text-[#5B21B6] dark:text-[#C4B5FD]"
                        : "hover:bg-[var(--surface-hover)] text-[var(--text-primary)]"
                    }`}
                  >
                    <div className="flex items-center justify-between text-xs font-medium">
                      <span>SIM Cloud</span>
                      <span className="text-[10px] text-[var(--text-muted)]">
                        {providerStatus?.cloud_enabled && providerStatus?.gemini_configured
                          ? "Configured"
                          : "Opt-in"}
                      </span>
                    </div>
                    <div className="text-[11px] text-[var(--text-secondary)]">
                      Fast online assistance · {providerStatus?.gemini_model || "gemini-3.1-flash-lite"}
                    </div>
                  </button>
                </div>
              )}
            </div>

            {isStreaming ? (
              <button
                type="button"
                onClick={handleStop}
                aria-label="Stop generation"
                className="w-8 h-8 rounded-full bg-[#C62828] hover:opacity-90 text-white flex items-center justify-center transition-opacity"
              >
                <Square className="w-3.5 h-3.5 fill-current" />
              </button>
            ) : (
              <button
                type="button"
                onClick={() => sendMessage()}
                disabled={!input.trim() && !pendingFile}
                aria-label="Send message"
                data-testid="send-message-btn"
                className="w-8 h-8 rounded-full bg-[#6D28D9] hover:bg-[#5B21B6] active:bg-[#4C1D95] disabled:opacity-35 text-white flex items-center justify-center transition-colors duration-150"
              >
                <ArrowUp className="w-4 h-4" />
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );

  return (
    <div className="relative flex flex-col h-full w-full bg-[var(--background)]">
      {/* Cloud Processing Consent Modal */}
      {showCloudConsentModal && (
        <div
          role="dialog"
          aria-modal="true"
          data-testid="cloud-consent-modal"
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
        >
          <div className="max-w-md w-full rounded-2xl border border-[var(--border)] bg-[var(--surface)] p-6 space-y-3.5 shadow-xl">
            <div className="flex items-center gap-2 text-[15px] font-semibold text-[var(--text-primary)]">
              <Cloud className="w-4 h-4 text-[#6D28D9] dark:text-[#A78BFA]" />
              <span>Use SIM Cloud (Google Gemini)?</span>
            </div>
            <p className="text-[13px] text-[var(--text-secondary)] leading-relaxed">
              Messages you send while <strong>SIM Cloud</strong> is active will be processed by Google's Gemini API (
              <code className="font-mono text-xs">{providerStatus?.gemini_model || "gemini-3.1-flash-lite"}</code>).
              Free-tier content may be used by Google for product improvement.
            </p>
            <p className="text-[13px] text-[var(--text-secondary)] leading-relaxed">
              Your saved content, personal goals, prior local chats, and <strong>SIM Shield</strong> data are{" "}
              <strong>never</strong> sent automatically.
            </p>
            <div className="flex items-center justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => {
                  setShowCloudConsentModal(false);
                  setSelectedProvider("local");
                }}
                className="px-3.5 py-2 rounded-lg border border-[var(--border)] hover:bg-[var(--surface-hover)] text-xs font-medium text-[var(--text-primary)]"
              >
                Stay Local
              </button>
              <button
                type="button"
                data-testid="confirm-cloud-consent-btn"
                onClick={() => {
                  setCloudConsentApproved(true);
                  setSelectedProvider("cloud");
                  setShowCloudConsentModal(false);
                }}
                className="px-3.5 py-2 rounded-lg bg-[#6D28D9] hover:bg-[#5B21B6] text-white text-xs font-medium"
              >
                Continue with SIM Cloud
              </button>
            </div>
          </div>
        </div>
      )}

      {selectedProvider === "local" && health && !health.ollama_connected && (
        <div className="mx-auto max-w-[780px] w-full px-4 pt-3">
          <div className="px-3.5 py-2 rounded-lg bg-[#B45309]/10 border border-[#B45309]/25 text-[#B45309] dark:text-[#F59E0B] text-xs flex items-center gap-2">
            <AlertTriangle className="w-3.5 h-3.5 shrink-0" />
            <span>
              Local Ollama is offline. Start Ollama with <code className="font-mono">{health.ollama_model}</code> or switch to SIM Cloud.
            </span>
          </div>
        </div>
      )}

      {isWelcome ? (
        /* Centered, Left-Aligned Editorial Welcome Workspace */
        <div className="flex-1 overflow-y-auto px-4 sm:px-6 flex flex-col justify-center py-8">
          <div className="w-full max-w-[780px] mx-auto space-y-6">
            <div className="space-y-1.5">
              <h1 className="font-display text-[28px] sm:text-[38px] font-semibold tracking-tight text-[var(--text-primary)] leading-tight">
                {displayName ? (
                  <>
                    {getTimeGreeting()},{" "}
                    <span className="text-[#6D28D9] dark:text-[#A78BFA]">{displayName}</span>.
                  </>
                ) : (
                  <>
                    {getTimeGreeting()}.{" "}
                    <span className="text-[#6D28D9] dark:text-[#A78BFA]">What would you like to explore?</span>
                  </>
                )}
              </h1>
              {displayName && (
                <p className="text-[15px] text-[var(--text-secondary)]">What would you like to explore today?</p>
              )}
            </div>

            {composerElement}

            {/* Minimal Interactive Suggestion Rows (No heavy boxed cards) */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-x-6 gap-y-1 pt-1">
              {SUGGESTIONS.map((s) => {
                const Icon = s.icon;
                return (
                  <button
                    key={s.label}
                    type="button"
                    onClick={() => {
                      if (s.isShield) {
                        onOpenShield();
                      } else {
                        if (s.capabilityId) setSelectedCapability(s.capabilityId);
                        if (s.prompt) setInput(s.prompt);
                        textareaRef.current?.focus();
                      }
                    }}
                    className="flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-left text-[13.5px] text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-[var(--surface-hover)] transition-colors duration-150"
                  >
                    <Icon className="w-4 h-4 text-[#6D28D9] dark:text-[#A78BFA] shrink-0" />
                    <span>{s.label}</span>
                  </button>
                );
              })}
            </div>
          </div>
        </div>
      ) : (
        /* Active Conversation Thread */
        <>
          <div
            ref={scrollContainerRef}
            onScroll={handleScroll}
            className="flex-1 overflow-y-auto px-4 sm:px-6 py-6"
          >
            <div className="max-w-[780px] mx-auto space-y-6">
              {messages.map((msg) => (
                <div key={msg.id} className={`flex gap-3 ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
                  {msg.role === "assistant" && <AssistantAvatar size={28} />}

                  <div className={`group ${msg.role === "user" ? "max-w-[78%]" : "flex-1 max-w-[700px] min-w-0"}`}>
                    {msg.role === "user" ? (
                      editingMsgId === msg.id ? (
                        <div className="rounded-2xl border border-[#8B5CF6] bg-[var(--surface)] p-3 space-y-2">
                          <textarea
                            rows={3}
                            value={editingMsgText}
                            onChange={(e) => setEditingMsgText(e.target.value)}
                            className="w-full text-[15px] bg-transparent text-[var(--text-primary)] focus:outline-none"
                          />
                          <div className="flex justify-end gap-2">
                            <button
                              type="button"
                              onClick={() => setEditingMsgId(null)}
                              className="px-2.5 py-1 text-xs rounded-lg border border-[var(--border)]"
                            >
                              Cancel
                            </button>
                            <button
                              type="button"
                              onClick={() => handleSaveEditMessage(msg)}
                              className="px-2.5 py-1 text-xs rounded-lg bg-[#6D28D9] text-white font-medium"
                            >
                              Save & Resend
                            </button>
                          </div>
                        </div>
                      ) : (
                        <div className="space-y-1">
                          <div className="px-4 py-2.5 rounded-2xl rounded-br-md bg-[var(--lavender-muted)] border border-[var(--border)] text-[var(--text-primary)] text-[15px] leading-relaxed whitespace-pre-wrap">
                            {msg.content}
                          </div>
                          <div className="flex justify-end opacity-0 group-hover:opacity-100 group-focus-within:opacity-100 transition-opacity">
                            <button
                              type="button"
                              onClick={() => {
                                setEditingMsgId(msg.id);
                                setEditingMsgText(msg.content);
                              }}
                              className="inline-flex items-center gap-1 px-2 py-0.5 text-[11px] text-[var(--text-muted)] hover:text-[#6D28D9]"
                            >
                              <Pencil className="w-3 h-3" />
                              <span>Edit</span>
                            </button>
                          </div>
                        </div>
                      )
                    ) : (
                      <div className="space-y-2">
                        <MarkdownRenderer content={msg.content} />
                        <div className="flex items-center gap-2 pt-0.5 opacity-0 group-hover:opacity-100 group-focus-within:opacity-100 transition-opacity">
                          <button
                            type="button"
                            onClick={() => copyMessage(msg.id, msg.content)}
                            className="inline-flex items-center gap-1 px-2 py-1 rounded-md text-[11px] text-[var(--text-muted)] hover:text-[var(--text-primary)] hover:bg-[var(--surface-hover)]"
                          >
                            {copiedMsgId === msg.id ? (
                              <Check className="w-3 h-3 text-[#15803D]" />
                            ) : (
                              <Copy className="w-3 h-3" />
                            )}
                            <span>{copiedMsgId === msg.id ? "Copied" : "Copy"}</span>
                          </button>
                          <button
                            type="button"
                            onClick={handleRegenerate}
                            className="inline-flex items-center gap-1 px-2 py-1 rounded-md text-[11px] text-[var(--text-muted)] hover:text-[var(--text-primary)] hover:bg-[var(--surface-hover)]"
                          >
                            <RefreshCw className="w-3 h-3" />
                            <span>Regenerate</span>
                          </button>
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              ))}

              {isStreaming && (
                <div className="flex gap-3 justify-start">
                  <AssistantAvatar size={28} />
                  <div className="flex-1 max-w-[700px] min-w-0 space-y-2">
                    {stageLabel && (
                      <div className="text-xs text-[#6D28D9] dark:text-[#A78BFA] font-medium">
                        {stageLabel}...
                      </div>
                    )}
                    {streamingText && <MarkdownRenderer content={streamingText} />}
                    {!streamingText && !stageLabel && (
                      <div className="text-xs text-[var(--text-muted)]">Generating response...</div>
                    )}
                  </div>
                </div>
              )}

              {!isStreaming &&
                lastAssistantMeta?.follow_up_questions &&
                lastAssistantMeta.follow_up_questions.length > 0 && (
                  <div className="flex flex-wrap gap-2 pl-10">
                    {lastAssistantMeta.follow_up_questions.map((q) => (
                      <button
                        key={q}
                        type="button"
                        onClick={() => sendMessage(q)}
                        className="text-xs px-3 py-1.5 rounded-lg border border-[var(--border)] bg-[var(--surface)] hover:border-[#8B5CF6] text-[var(--text-secondary)] hover:text-[var(--text-primary)] transition-colors"
                      >
                        {q}
                      </button>
                    ))}
                  </div>
                )}

              <div ref={bottomRef} />
            </div>
          </div>

          {showScrollBtn && (
            <button
              type="button"
              onClick={scrollToBottom}
              aria-label="Scroll to bottom"
              className="absolute bottom-36 right-6 p-2 rounded-full bg-[var(--surface)] border border-[var(--border)] shadow-md text-[var(--text-primary)] hover:border-[#8B5CF6]"
            >
              <ArrowDown className="w-4 h-4" />
            </button>
          )}

          {uploadNotice && (
            <div className="max-w-[780px] mx-auto w-full px-4 mb-2">
              <div className="px-3.5 py-2 rounded-lg bg-[var(--lavender-muted)] border border-[var(--border)] text-[#5B21B6] dark:text-[#C4B5FD] text-xs">
                {uploadNotice}
              </div>
            </div>
          )}

          {errorMsg && (
            <div className="max-w-[780px] mx-auto w-full px-4 mb-2">
              <div className="px-3.5 py-2 rounded-lg bg-[#C62828]/10 border border-[#C62828]/25 text-[#C62828] dark:text-[#F87171] text-xs flex flex-wrap items-center justify-between gap-2">
                <span>{errorMsg}</span>
                <div className="flex items-center gap-2 shrink-0">
                  {lastFailedPrompt && fallbackAvailable && (
                    <button
                      type="button"
                      onClick={() => {
                        setSelectedProvider("local");
                        void sendMessage(lastFailedPrompt, undefined, "local");
                      }}
                      className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md bg-[var(--lavender)] text-[#5B21B6] dark:text-[#C4B5FD] font-medium"
                    >
                      <Cpu className="w-3 h-3" />
                      <span>Retry with SIM Local</span>
                    </button>
                  )}
                  {lastFailedPrompt && (
                    <button
                      type="button"
                      onClick={() => sendMessage(lastFailedPrompt)}
                      className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md bg-[#C62828]/15 font-medium"
                    >
                      <RotateCcw className="w-3 h-3" />
                      <span>Retry</span>
                    </button>
                  )}
                </div>
              </div>
            </div>
          )}

          <div className="px-4 sm:px-6 pb-4 pt-2 bg-[var(--background)]">{composerElement}</div>
        </>
      )}
    </div>
  );
}
