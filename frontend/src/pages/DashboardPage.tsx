import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Database, Sparkles, Trash2 } from "lucide-react";
import { api } from "../api/client";
import type { DashboardStats } from "../types";

interface DashboardPageProps {
  stats: DashboardStats | null;
  onRefresh: () => void;
}

const COLORS = ["#6D28D9", "#8B5CF6", "#A78BFA", "#C4B5FD", "#696575"];

export function DashboardPage({ stats, onRefresh }: DashboardPageProps) {
  const handleLoadDemo = async () => {
    await api.loadDemo();
    onRefresh();
  };

  const handleClearDemo = async () => {
    await api.clearDemo();
    onRefresh();
  };

  if (!stats) {
    return <div className="p-6 text-sm text-[var(--text-muted)]">Loading insights...</div>;
  }

  const isEmpty = stats.total_stored_content === 0 && stats.active_intentions === 0 && stats.completed_intentions === 0;

  const metrics = [
    { label: "Saved Content", value: stats.total_stored_content },
    { label: "Active Goals", value: stats.active_intentions },
    { label: "Completed Goals", value: stats.completed_intentions },
    { label: "Information Gaps", value: stats.pending_information_requirements },
  ];

  return (
    <div className="p-6 sm:p-8 max-w-5xl mx-auto space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="font-display text-2xl sm:text-[28px] font-semibold text-[var(--text-primary)]">
            Insights
          </h1>
          <p className="text-sm text-[var(--text-secondary)]">
            Live metrics computed from your local SQLite memory. Private SIM Shield sessions are never included.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={handleLoadDemo}
            className="px-3.5 py-2 rounded-lg bg-[#6D28D9] hover:bg-[#5B21B6] text-white text-xs font-medium flex items-center gap-1.5 transition-colors"
          >
            <Sparkles className="w-3.5 h-3.5" />
            <span>Load Demo Dataset</span>
          </button>
          {stats.demo_items_count > 0 && (
            <button
              type="button"
              onClick={handleClearDemo}
              className="px-3.5 py-2 rounded-lg border border-[var(--border)] bg-[var(--surface)] hover:text-[#C62828] text-[var(--text-secondary)] text-xs font-medium flex items-center gap-1.5 transition-colors"
            >
              <Trash2 className="w-3.5 h-3.5" />
              <span>Clear Demo ({stats.demo_items_count})</span>
            </button>
          )}
        </div>
      </div>

      {isEmpty ? (
        <div className="p-10 rounded-2xl border border-dashed border-[var(--border)] bg-[var(--background-secondary)] text-center space-y-3">
          <Database className="w-8 h-8 text-[#6D28D9] dark:text-[#A78BFA] mx-auto" />
          <div className="text-base font-medium text-[var(--text-primary)]">No database records yet</div>
          <p className="text-xs text-[var(--text-secondary)] max-w-md mx-auto">
            Save posts in Saved Content, create goals in My Goals, or load the labelled demo dataset to explore live analytics.
          </p>
        </div>
      ) : (
        <>
          {/* Compact Editorial Metric Strip */}
          <div className="grid grid-cols-2 lg:grid-cols-4 divide-y lg:divide-y-0 lg:divide-x divide-[var(--border)] rounded-xl border border-[var(--border)] bg-[var(--surface)]">
            {metrics.map((m) => (
              <div key={m.label} className="px-5 py-4 space-y-1">
                <div className="text-xs text-[var(--text-secondary)]">{m.label}</div>
                <div className="font-display text-2xl font-semibold text-[var(--text-primary)]">{m.value}</div>
              </div>
            ))}
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="p-5 rounded-xl border border-[var(--border)] bg-[var(--surface)]">
              <h2 className="text-sm font-semibold text-[var(--text-primary)] mb-4">Content Associated with Each Goal</h2>
              {stats.content_per_goal.length === 0 ? (
                <p className="text-xs text-[var(--text-muted)] py-8 text-center">No goal-linked content yet.</p>
              ) : (
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={stats.content_per_goal}>
                      <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" vertical={false} />
                      <XAxis dataKey="title" tick={{ fontSize: 11, fill: "var(--text-secondary)" }} axisLine={false} tickLine={false} />
                      <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: "var(--text-secondary)" }} axisLine={false} tickLine={false} />
                      <Tooltip />
                      <Bar dataKey="content_count" fill="#6D28D9" radius={[6, 6, 0, 0]} isAnimationActive={false} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>

            <div className="p-5 rounded-xl border border-[var(--border)] bg-[var(--surface)]">
              <h2 className="text-sm font-semibold text-[var(--text-primary)] mb-4">Saved Content by Platform</h2>
              {stats.platform_breakdown.length === 0 ? (
                <p className="text-xs text-[var(--text-muted)] py-8 text-center">No platform data yet.</p>
              ) : (
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={stats.platform_breakdown}
                        dataKey="count"
                        nameKey="platform"
                        cx="50%"
                        cy="50%"
                        outerRadius={82}
                        label
                        isAnimationActive={false}
                      >
                        {stats.platform_breakdown.map((_, idx) => (
                          <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              )}
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
            <div className="px-4 py-3 rounded-xl border border-[var(--border)] bg-[var(--background-secondary)]">
              <span className="text-[var(--text-secondary)]">Repeated concepts detected: </span>
              <span className="font-semibold text-[var(--text-primary)]">{stats.repeated_concepts_detected}</span>
            </div>
            <div className="px-4 py-3 rounded-xl border border-[var(--border)] bg-[var(--background-secondary)]">
              <span className="text-[var(--text-secondary)]">Retrieved historical solutions: </span>
              <span className="font-semibold text-[var(--text-primary)]">{stats.retrieved_historical_solutions}</span>
            </div>
            <div className="px-4 py-3 rounded-xl border border-[var(--border)] bg-[var(--background-secondary)]">
              <span className="text-[var(--text-secondary)]">Abandoned goals: </span>
              <span className="font-semibold text-[var(--text-primary)]">{stats.abandoned_intentions}</span>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
