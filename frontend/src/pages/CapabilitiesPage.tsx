import { ArrowRight, Layers } from "lucide-react";
import type { Capability } from "../types";

interface CapabilitiesPageProps {
  capabilities: Capability[];
  onTryInChat: (capability: Capability) => void;
}

export function CapabilitiesPage({ capabilities, onTryInChat }: CapabilitiesPageProps) {
  return (
    <div className="p-6 sm:p-8 max-w-5xl mx-auto space-y-6">
      <div>
        <h1 className="font-display text-2xl sm:text-[28px] font-semibold text-[var(--text-primary)]">
          15 Problem-Solving Capabilities
        </h1>
        <p className="text-sm text-[var(--text-secondary)]">
          Unified through SIM AI&apos;s Semantic Episodic Memory, Intent DNA, Knowledge Delta, and Information Debt engines.
        </p>
      </div>

      <div className="divide-y divide-[var(--border)] rounded-xl border border-[var(--border)] bg-[var(--surface)] overflow-hidden">
        {capabilities.map((cap) => (
          <div
            key={cap.id}
            className="px-5 py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 hover:bg-[var(--surface-hover)] transition-colors"
          >
            <div className="space-y-1 min-w-0">
              <div className="flex items-center gap-2 text-xs font-medium text-[#6D28D9] dark:text-[#A78BFA]">
                <Layers className="w-3.5 h-3.5 shrink-0" />
                <span>Capability #{cap.number}</span>
              </div>
              <h3 className="text-sm font-semibold text-[var(--text-primary)]">{cap.name}</h3>
              <p className="text-xs text-[var(--text-secondary)] leading-relaxed">
                {cap.short_description}
              </p>
            </div>

            <button
              type="button"
              onClick={() => onTryInChat(cap)}
              className="shrink-0 px-3.5 py-2 rounded-lg border border-[var(--border)] bg-[var(--background-secondary)] hover:border-[#6D28D9] hover:text-[#6D28D9] dark:hover:text-[#C4B5FD] text-xs font-medium inline-flex items-center gap-1.5 transition-colors"
            >
              <span>Try in Chat</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
