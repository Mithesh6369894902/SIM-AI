import { useState } from "react";
import { AlertCircle, CheckCircle2, Plus, Target, Trash2 } from "lucide-react";
import { api } from "../api/client";
import type { Intention } from "../types";

interface IntentionTrackerPageProps {
  intentions: Intention[];
  onRefresh: () => void;
}

const STATUS_OPTIONS = [
  "created",
  "in_progress",
  "information_insufficient",
  "information_sufficient",
  "action_attempted",
  "abandoned",
];

export function IntentionTrackerPage({ intentions, onRefresh }: IntentionTrackerPageProps) {
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [goalText, setGoalText] = useState("");
  const [constraintsText, setConstraintsText] = useState("");
  const [initialReq, setInitialReq] = useState("");
  const [newReqByIntent, setNewReqByIntent] = useState<Record<number, string>>({});
  const [evidenceByIntent, setEvidenceByIntent] = useState<Record<number, string>>({});
  const [error, setError] = useState<string | null>(null);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    const cleaned = goalText.trim();
    if (!cleaned) return;
    setError(null);
    const title = cleaned.split(/\r?\n/)[0].slice(0, 80);
    try {
      await api.createIntention({
        title,
        goal: cleaned,
        constraints: constraintsText
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean),
        initial_requirements: initialReq.trim()
          ? [{ description: initialReq.trim(), category: "pending_action" }]
          : [],
      });
      setGoalText("");
      setConstraintsText("");
      setInitialReq("");
      setShowCreateForm(false);
      onRefresh();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const handleStatusChange = async (id: number, status: string) => {
    setError(null);
    try {
      await api.updateIntention(id, { status });
      onRefresh();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const handleConfirmOutcome = async (id: number) => {
    setError(null);
    try {
      await api.confirmOutcome(id, {
        confirmed_by_user: true,
        completion_evidence: evidenceByIntent[id] || undefined,
      });
      onRefresh();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const handleAddReq = async (id: number) => {
    const desc = (newReqByIntent[id] || "").trim();
    if (!desc) return;
    await api.addRequirement(id, { description: desc, category: "pending_action" });
    setNewReqByIntent((prev) => ({ ...prev, [id]: "" }));
    onRefresh();
  };

  const handleToggleReq = async (intentId: number, reqId: number, current: string) => {
    await api.updateRequirement(intentId, reqId, current === "resolved" ? "unresolved" : "resolved");
    onRefresh();
  };

  return (
    <div className="p-6 sm:p-8 max-w-4xl mx-auto space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="font-display text-2xl sm:text-[28px] font-semibold text-[var(--text-primary)]">
          My Goals
        </h1>
        {(intentions.length > 0 || showCreateForm) && (
          <button
            type="button"
            data-testid="open-create-goal-btn"
            onClick={() => setShowCreateForm((v) => !v)}
            className="px-3.5 py-2 rounded-lg bg-[#6D28D9] hover:bg-[#5B21B6] text-white text-xs font-medium inline-flex items-center gap-1.5 transition-colors"
          >
            <Plus className="w-3.5 h-3.5" />
            <span>Create goal</span>
          </button>
        )}
      </div>

      {error && (
        <div className="p-3 rounded-xl bg-[#C62828]/10 border border-[#C62828]/25 text-[#C62828] dark:text-[#F87171] text-xs flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {showCreateForm && (
        <form
          onSubmit={handleCreate}
          data-testid="create-goal-form"
          className="p-5 rounded-xl border border-[var(--border)] bg-[var(--surface)] space-y-3"
        >
          <div className="text-sm font-semibold flex items-center gap-2 text-[var(--text-primary)]">
            <Target className="w-4 h-4 text-[#6D28D9] dark:text-[#A78BFA]" />
            <span>New Personal Goal</span>
          </div>
          <textarea
            required
            rows={3}
            value={goalText}
            onChange={(e) => setGoalText(e.target.value)}
            placeholder="Describe what you want to achieve in your own words..."
            className="w-full px-3.5 py-2.5 rounded-lg bg-[var(--background-secondary)] border border-[var(--border)] text-sm text-[var(--text-primary)] focus:outline-none focus:border-[#8B5CF6]"
          />
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <input
              value={constraintsText}
              onChange={(e) => setConstraintsText(e.target.value)}
              placeholder="Optional constraints (comma-separated)"
              className="px-3 py-2 rounded-lg bg-[var(--background-secondary)] border border-[var(--border)] text-xs text-[var(--text-primary)] focus:outline-none focus:border-[#8B5CF6]"
            />
            <input
              value={initialReq}
              onChange={(e) => setInitialReq(e.target.value)}
              placeholder="Optional first step or question"
              className="px-3 py-2 rounded-lg bg-[var(--background-secondary)] border border-[var(--border)] text-xs text-[var(--text-primary)] focus:outline-none focus:border-[#8B5CF6]"
            />
          </div>
          <div className="flex justify-end gap-2">
            <button
              type="button"
              onClick={() => setShowCreateForm(false)}
              className="px-3.5 py-2 rounded-lg border border-[var(--border)] text-xs font-medium text-[var(--text-secondary)]"
            >
              Cancel
            </button>
            <button
              type="submit"
              data-testid="submit-create-goal-btn"
              className="px-4 py-2 rounded-lg bg-[#6D28D9] hover:bg-[#5B21B6] text-white text-xs font-medium"
            >
              Save Goal
            </button>
          </div>
        </form>
      )}

      {intentions.length === 0 && !showCreateForm ? (
        <div
          data-testid="empty-goals-state"
          className="py-16 px-6 rounded-2xl border border-dashed border-[var(--border)] bg-[var(--background-secondary)] text-center space-y-4"
        >
          <p className="text-sm text-[var(--text-secondary)]">You haven&apos;t added any goals yet.</p>
          <button
            type="button"
            data-testid="empty-create-goal-btn"
            onClick={() => setShowCreateForm(true)}
            className="px-4 py-2 rounded-lg bg-[#6D28D9] hover:bg-[#5B21B6] text-white text-xs font-medium inline-flex items-center gap-1.5 transition-colors"
          >
            <Plus className="w-3.5 h-3.5" />
            <span>Create goal</span>
          </button>
        </div>
      ) : (
        <div className="space-y-4">
          {intentions.map((intent) => (
            <div
              key={intent.id}
              className="p-5 rounded-xl border border-[var(--border)] bg-[var(--surface)] space-y-3"
            >
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div className="space-y-1">
                  <h2 className="text-sm font-semibold text-[var(--text-primary)]">{intent.title}</h2>
                  {intent.goal !== intent.title && (
                    <p className="text-xs text-[var(--text-secondary)]">{intent.goal}</p>
                  )}
                </div>

                <div className="flex items-center gap-2">
                  <select
                    value={intent.status}
                    onChange={(e) => handleStatusChange(intent.id, e.target.value)}
                    className="text-xs px-2.5 py-1.5 rounded-lg bg-[var(--background-secondary)] border border-[var(--border)] text-[var(--text-primary)]"
                  >
                    {STATUS_OPTIONS.map((st) => (
                      <option key={st} value={st}>
                        {st.replace(/_/g, " ")}
                      </option>
                    ))}
                    {intent.status.startsWith("completed_") && (
                      <option value={intent.status}>{intent.status.replace(/_/g, " ")}</option>
                    )}
                  </select>

                  <button
                    type="button"
                    onClick={async () => {
                      await api.deleteIntention(intent.id);
                      onRefresh();
                    }}
                    aria-label="Delete goal"
                    className="p-1.5 rounded-lg text-[var(--text-muted)] hover:text-[#C62828]"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>

              {intent.requirements.length > 0 && (
                <div className="space-y-1.5 pt-1">
                  {intent.requirements.map((r) => (
                    <label
                      key={r.id}
                      className="flex items-start gap-2 text-xs text-[var(--text-secondary)] cursor-pointer"
                    >
                      <input
                        type="checkbox"
                        checked={r.status === "resolved"}
                        onChange={() => handleToggleReq(intent.id, r.id, r.status)}
                        className="mt-0.5 accent-[#6D28D9]"
                      />
                      <span className={r.status === "resolved" ? "line-through opacity-60" : ""}>
                        {r.description}
                      </span>
                    </label>
                  ))}
                </div>
              )}

              <div className="flex flex-wrap gap-2 pt-1">
                <input
                  value={newReqByIntent[intent.id] || ""}
                  onChange={(e) =>
                    setNewReqByIntent((prev) => ({ ...prev, [intent.id]: e.target.value }))
                  }
                  placeholder="Add an optional step or note..."
                  className="flex-1 min-w-[180px] px-3 py-1.5 rounded-lg bg-[var(--background-secondary)] border border-[var(--border)] text-xs text-[var(--text-primary)] focus:outline-none focus:border-[#8B5CF6]"
                />
                <button
                  type="button"
                  onClick={() => handleAddReq(intent.id)}
                  className="px-3 py-1.5 rounded-lg border border-[var(--border)] hover:border-[#6D28D9] text-xs font-medium text-[var(--text-primary)]"
                >
                  Add
                </button>
              </div>

              {!intent.status.startsWith("completed_") && (
                <div className="flex flex-wrap items-center gap-2 pt-2 border-t border-[var(--border)]">
                  <input
                    value={evidenceByIntent[intent.id] || ""}
                    onChange={(e) =>
                      setEvidenceByIntent((prev) => ({ ...prev, [intent.id]: e.target.value }))
                    }
                    placeholder="Optional completion note..."
                    className="flex-1 min-w-[180px] px-3 py-1.5 rounded-lg bg-[var(--background-secondary)] border border-[var(--border)] text-xs text-[var(--text-primary)]"
                  />
                  <button
                    type="button"
                    onClick={() => handleConfirmOutcome(intent.id)}
                    className="px-3 py-1.5 rounded-lg bg-[#6D28D9] hover:bg-[#5B21B6] text-white text-xs font-medium inline-flex items-center gap-1.5"
                  >
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    <span>Mark Completed</span>
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
