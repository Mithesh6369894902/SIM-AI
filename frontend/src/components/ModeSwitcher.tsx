import { MessageSquare, Shield } from "lucide-react";

export type AppMode = "intelligence" | "shield";

interface ModeSwitcherProps {
  mode: AppMode;
  onSwitchMode: (mode: AppMode) => void;
}

export function ModeSwitcher({ mode, onSwitchMode }: ModeSwitcherProps) {
  return (
    <div
      role="tablist"
      aria-label="Operating mode"
      className="inline-flex items-center p-0.5 rounded-lg bg-[var(--sidebar-background)] border border-[var(--border)]"
    >
      <button
        type="button"
        role="tab"
        aria-selected={mode === "intelligence"}
        onClick={() => onSwitchMode("intelligence")}
        className={`flex items-center gap-1.5 px-3 py-1 rounded-md text-xs font-medium transition-colors duration-150 ${
          mode === "intelligence"
            ? "bg-[var(--surface)] text-[#6D28D9] dark:text-[#C4B5FD] shadow-sm border border-[var(--border)]"
            : "text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
        }`}
      >
        <MessageSquare className="w-3.5 h-3.5" />
        <span>SIM Intelligence</span>
      </button>

      <button
        type="button"
        role="tab"
        aria-selected={mode === "shield"}
        onClick={() => onSwitchMode("shield")}
        className={`flex items-center gap-1.5 px-3 py-1 rounded-md text-xs font-medium transition-colors duration-150 ${
          mode === "shield"
            ? "bg-[var(--surface)] text-[#6D28D9] dark:text-[#C4B5FD] shadow-sm border border-[var(--border)]"
            : "text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
        }`}
      >
        <Shield className="w-3.5 h-3.5" />
        <span>SIM Shield</span>
      </button>
    </div>
  );
}
