import {
  AlertTriangle,
  ChevronDown,
  ChevronUp,
  EyeOff,
  RefreshCw,
  RotateCcw,
  ShieldCheck,
  Sparkles,
  Square,
} from "lucide-react";
import { useState } from "react";
import type {
  ShieldAnalyzeResult,
  ShieldAssessmentLevel,
  ShieldExplainAction,
  ShieldExplainResult,
  ShieldLanguage,
} from "../types/shield";
import { ShieldExpiryTimer } from "./ShieldExpiryTimer";

interface ShieldPrivacyScannerProps {
  result: ShieldAnalyzeResult;
  remainingSeconds: number | null;
  explanation: ShieldExplainResult | null;
  explainLoading: boolean;
  explainError: string | null;
  explainLanguage: ShieldLanguage;
  onChangeLanguage: (lang: ShieldLanguage) => void;
  onRequestExplain: (action: ShieldExplainAction) => void;
  onCancelExplain: () => void;
  onStartFresh: () => void;
}

const LEVEL_STYLES: Record<
  ShieldAssessmentLevel,
  { label: string; opening: string; badgeClass: string; borderClass: string }
> = {
  insufficient_context: {
    label: "Insufficient Context",
    opening: "There isn't quite enough context here yet to see a clear pattern.",
    badgeClass: "bg-[var(--background-secondary)] text-[var(--text-secondary)] border border-[var(--border)]",
    borderClass: "border-[var(--border)]",
  },
  no_clear_indicators_detected: {
    label: "No Clear Indicators Detected",
    opening: "Our automated checks didn't spot clear manipulation, threat, or scam patterns in what you shared.",
    badgeClass: "bg-[var(--lavender-muted)] text-[#5B21B6] dark:text-[#C4B5FD] border border-[var(--border)]",
    borderClass: "border-[var(--border)]",
  },
  potential_concern: {
    label: "Potential Concern",
    opening: "A few details here look worth pausing to examine carefully.",
    badgeClass: "bg-[#B45309]/10 text-[#B45309] dark:text-[#F59E0B] border border-[#B45309]/25",
    borderClass: "border-[#B45309]/35",
  },
  elevated_concern: {
    label: "Elevated Concern",
    opening: "Several patterns here suggest pressure, risk, or boundary crossing.",
    badgeClass: "bg-[#B45309]/15 text-[#B45309] dark:text-[#F59E0B] border border-[#B45309]/35",
    borderClass: "border-[#B45309]/45",
  },
  urgent_safety_concern: {
    label: "Urgent Safety Concern",
    opening: "This contains serious safety or coercion signals. Your wellbeing comes first.",
    badgeClass: "bg-[#C62828]/10 text-[#C62828] dark:text-[#F87171] border border-[#C62828]/30",
    borderClass: "border-[#C62828]/45",
  },
};

const FOLLOW_UP_ACTIONS: { action: ShieldExplainAction; label: string }[] = [
  { action: "explain", label: "Explain why flagged" },
  { action: "next_steps", label: "What should I do next?" },
  { action: "protect_privacy", label: "Protect my privacy" },
  { action: "simplify", label: "Simpler words" },
  { action: "patterns", label: "Show patterns" },
];

export function ShieldPrivacyScanner({
  result,
  remainingSeconds,
  explanation,
  explainLoading,
  explainError,
  explainLanguage,
  onChangeLanguage,
  onRequestExplain,
  onCancelExplain,
  onStartFresh,
}: ShieldPrivacyScannerProps) {
  const [expandedInd, setExpandedInd] = useState<string | null>(null);
  const style = LEVEL_STYLES[result.assessment_level];

  return (
    <div
      data-testid="shield-analysis-result"
      aria-live="polite"
      className={`rounded-2xl border ${style.borderClass} bg-[var(--surface)] p-5 sm:p-6 space-y-5`}
    >
      {/* 1. Supportive Opening & Deterministic Assessment */}
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="space-y-2">
          <div className="text-[11px] font-medium uppercase tracking-wider text-[#6D28D9] dark:text-[#A78BFA]">
            SIM Shield · Deterministic Assessment (Input Cleared)
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <span
              data-testid="shield-assessment-level"
              className={`px-3 py-1 rounded-md text-xs font-semibold ${style.badgeClass}`}
            >
              {style.label}
            </span>
            {result.detected_categories.map((cat) => (
              <span
                key={cat}
                className="px-2 py-0.5 rounded-md bg-[var(--background-secondary)] border border-[var(--border)] text-[11px] font-medium capitalize text-[var(--text-secondary)]"
              >
                {cat}
              </span>
            ))}
          </div>
          <p className="text-sm text-[var(--text-primary)] leading-relaxed">{style.opening}</p>
        </div>
        <ShieldExpiryTimer remainingSeconds={remainingSeconds} />
      </div>

      {/* Immediate Protective Guidance when urgent */}
      {result.immediate_guidance && (
        <div
          role="alert"
          data-testid="shield-immediate-guidance"
          className="p-3.5 rounded-xl bg-[#C62828]/8 border border-[#C62828]/30 text-[#C62828] dark:text-[#F87171] text-xs flex items-start gap-2.5 leading-relaxed"
        >
          <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
          <span>{result.immediate_guidance}</span>
        </div>
      )}

      {/* 2. What We Noticed & Supporting Message Positions */}
      {result.indicators.length > 0 && (
        <div className="space-y-2">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-[var(--text-secondary)]">
            What We Noticed ({result.indicators.length})
          </h3>
          <div className="divide-y divide-[var(--border)] rounded-xl border border-[var(--border)] bg-[var(--background-secondary)] overflow-hidden">
            {result.indicators.map((ind) => {
              const key = `${ind.category}:${ind.indicator_id}`;
              const isOpen = expandedInd === key;
              return (
                <div key={key} className="text-xs">
                  <button
                    type="button"
                    onClick={() => setExpandedInd(isOpen ? null : key)}
                    className="w-full px-3.5 py-2.5 flex items-center justify-between gap-2 text-left hover:bg-[var(--surface-hover)] transition-colors"
                  >
                    <div className="flex items-center gap-2 min-w-0">
                      <span className="font-medium capitalize text-[var(--text-primary)]">
                        {ind.indicator_id.replace(/_/g, " ")}
                      </span>
                      <span className="text-[11px] text-[var(--text-muted)]">
                        ({ind.category} · Line {ind.message_indexes.join(", ")})
                      </span>
                    </div>
                    {isOpen ? <ChevronUp className="w-4 h-4 shrink-0 text-[var(--text-muted)]" /> : <ChevronDown className="w-4 h-4 shrink-0 text-[var(--text-muted)]" />}
                  </button>
                  {isOpen && (
                    <div className="px-3.5 pb-3 pt-1.5 space-y-1 text-[var(--text-secondary)] border-t border-[var(--border)] bg-[var(--surface)]">
                      <p>{ind.explanation}</p>
                      <p>
                        <strong>Context:</strong> {ind.contextual_relationship} ({ind.context_type})
                      </p>
                      <p className="text-[11px] text-[var(--text-muted)]">
                        <strong>Limitation:</strong> {ind.limitations}
                      </p>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* 3. Why It Matters (Chronological Escalation) */}
      {result.escalation_patterns.length > 0 && (
        <div className="space-y-2">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-[#B45309] dark:text-[#F59E0B]">
            Why It Matters — Chronological Escalation
          </h3>
          {result.escalation_patterns.map((esc) => (
            <div
              key={esc.pattern_id}
              className="p-3 rounded-xl bg-[#B45309]/8 border border-[#B45309]/25 text-xs space-y-1"
            >
              <div className="font-medium text-[var(--text-primary)] capitalize">
                {esc.pattern_id.replace(/_/g, " ")} · Line(s) {esc.message_indexes.join(", ")}
              </div>
              <p className="text-[var(--text-secondary)]">{esc.description}</p>
            </div>
          ))}
        </div>
      )}

      {/* 4. What You Can Do (Approved Protective Guidance) */}
      <div className="space-y-2">
        <div className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-[#6D28D9] dark:text-[#A78BFA]">
          <ShieldCheck className="w-3.5 h-3.5" />
          <span>What You Can Do</span>
        </div>
        <ul className="list-disc pl-5 space-y-1.5 text-xs text-[var(--text-primary)] leading-relaxed">
          {(explanation?.approved_guidance?.length
            ? explanation.approved_guidance.map((g) => g.text)
            : result.recommended_actions
          ).map((act, idx) => (
            <li key={idx}>{act}</li>
          ))}
        </ul>
      </div>

      {/* 5. Optional Local AI Explanation */}
      <div className="rounded-xl border border-[var(--border)] bg-[var(--background-secondary)] p-4 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2 text-xs font-medium text-[var(--text-primary)]">
            <Sparkles className="w-3.5 h-3.5 text-[#6D28D9] dark:text-[#A78BFA]" />
            <span>Optional Local AI Explanation (Minimized Context Only)</span>
          </div>
          <div className="flex items-center gap-2">
            <select
              aria-label="Explanation language"
              data-testid="shield-language-select"
              value={explainLanguage}
              onChange={(e) => onChangeLanguage(e.target.value as ShieldLanguage)}
              className="text-xs px-2.5 py-1 rounded-lg bg-[var(--surface)] border border-[var(--border)] text-[var(--text-primary)]"
            >
              <option value="en">English</option>
              <option value="ta">Tamil (தமிழ்)</option>
              <option value="tanglish">Tanglish</option>
            </select>

            {explainLoading ? (
              <button
                type="button"
                data-testid="shield-explain-cancel"
                onClick={onCancelExplain}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#C62828] text-white text-xs font-medium"
              >
                <Square className="w-3 h-3 fill-current" />
                <span>Cancel</span>
              </button>
            ) : (
              <button
                type="button"
                data-testid="shield-explain-button"
                onClick={() => onRequestExplain("explain")}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#6D28D9] hover:bg-[#5B21B6] text-white text-xs font-medium transition-colors"
              >
                {explanation ? <RefreshCw className="w-3 h-3" /> : <Sparkles className="w-3 h-3" />}
                <span>{explanation ? "Retry Explanation" : "Explain with SIM AI"}</span>
              </button>
            )}
          </div>
        </div>

        <div className="flex flex-wrap gap-1.5">
          {FOLLOW_UP_ACTIONS.map((f) => (
            <button
              key={f.action}
              type="button"
              disabled={explainLoading}
              onClick={() => onRequestExplain(f.action)}
              className="text-[11px] px-2.5 py-1 rounded-lg border border-[var(--border)] bg-[var(--surface)] hover:border-[#8B5CF6] text-[var(--text-secondary)] hover:text-[var(--text-primary)] disabled:opacity-50 transition-colors"
            >
              {f.label}
            </button>
          ))}
        </div>

        {explainError && (
          <div className="text-xs text-[#C62828] dark:text-[#F87171]">{explainError}</div>
        )}

        {explanation && (
          <div data-testid="shield-explanation-card" className="space-y-2 text-xs pt-1">
            <div className="flex flex-wrap items-center gap-2 text-[11px]">
              <span className="px-2 py-0.5 rounded-md font-medium bg-[var(--lavender)] text-[#5B21B6] dark:text-[#C4B5FD]">
                {explanation.used_llm
                  ? `Local Qwen2.5:3b (${explanation.llm_latency_ms} ms)`
                  : "Offline Fallback Guidance"}
              </span>
              {explanation.fallback_reason && (
                <span className="text-[var(--text-muted)]">{explanation.fallback_reason}</span>
              )}
            </div>

            <p className="font-medium text-[var(--text-primary)]">{explanation.supportive_opening}</p>
            <p className="text-[var(--text-secondary)] leading-relaxed">{explanation.explanation}</p>
            <p className="text-[var(--text-muted)]">
              <strong>Uncertainty:</strong> {explanation.uncertainty}
            </p>
            {explanation.optional_clarification && (
              <p className="text-[var(--text-muted)]">
                <strong>Clarification:</strong> {explanation.optional_clarification}
              </p>
            )}
          </div>
        )}
      </div>

      {/* 6. Masked Preview & Privacy/Expiry */}
      {result.masked_text !== null && (
        <div className="space-y-1.5">
          <div className="flex items-center gap-1.5 text-xs font-medium text-[var(--text-primary)]">
            <EyeOff className="w-3.5 h-3.5 text-[#6D28D9] dark:text-[#A78BFA]" />
            <span>
              Privacy Masking: {result.total_redactions} item(s) masked ({result.processing_ms} ms)
            </span>
          </div>
          <pre
            data-testid="shield-masked-preview"
            className="p-3 rounded-xl bg-[var(--background-secondary)] border border-[var(--border)] text-xs font-mono text-[var(--text-primary)] whitespace-pre-wrap break-words"
          >
            {result.masked_text}
          </pre>
        </div>
      )}

      <div className="text-[11px] text-[var(--text-muted)] space-y-1 border-t border-[var(--border)] pt-3">
        {result.uncertainty.map((u, i) => (
          <p key={`u-${i}`}>• Uncertainty: {u}</p>
        ))}
        {result.limitations.map((lim, i) => (
          <p key={`l-${i}`}>• {lim}</p>
        ))}
      </div>

      <button
        type="button"
        data-testid="shield-start-fresh"
        onClick={onStartFresh}
        className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-[var(--background-secondary)] hover:bg-[var(--surface-hover)] border border-[var(--border)] text-xs font-medium text-[var(--text-primary)] transition-colors"
      >
        <RotateCcw className="w-3.5 h-3.5" />
        <span>Start a fresh check</span>
      </button>
    </div>
  );
}
