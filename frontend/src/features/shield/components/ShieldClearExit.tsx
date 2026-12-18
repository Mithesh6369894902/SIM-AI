import { LogOut } from "lucide-react";

interface ShieldClearExitProps {
  onClearAndExit: () => void;
}

export function ShieldClearExit({ onClearAndExit }: ShieldClearExitProps) {
  return (
    <button
      type="button"
      data-testid="shield-clear-exit"
      onClick={onClearAndExit}
      className="inline-flex items-center gap-2 px-3.5 py-2 rounded-lg border border-[var(--border)] bg-[var(--surface)] hover:border-[#C62828]/50 hover:text-[#C62828] dark:hover:text-[#F87171] text-[var(--text-primary)] text-xs font-medium transition-colors focus:outline-none focus:ring-2 focus:ring-[#8B5CF6]/40"
      title="Clear temporary Shield state and exit to standard view"
    >
      <LogOut className="w-3.5 h-3.5" />
      <span>Clear &amp; Exit</span>
    </button>
  );
}
