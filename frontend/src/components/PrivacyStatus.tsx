import { Database, Lock } from "lucide-react";
import type { AppMode } from "./ModeSwitcher";

export function PrivacyStatus({ mode }: { mode: AppMode }) {
  if (mode === "shield") {
    return (
      <div
        data-testid="privacy-status-shield"
        className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-[var(--lavender-muted)] border border-[var(--border)] text-[11px] font-medium text-[#6D28D9] dark:text-[#C4B5FD]"
      >
        <Lock className="w-3 h-3" />
        <span>Private · No Persistent Storage</span>
      </div>
    );
  }

  return (
    <div
      data-testid="privacy-status-standard"
      className="hidden sm:inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-[11px] font-medium text-[var(--text-secondary)]"
    >
      <Database className="w-3 h-3" />
      <span>Local Memory</span>
    </div>
  );
}
