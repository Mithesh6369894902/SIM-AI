import { Clock } from "lucide-react";

export function ShieldExpiryTimer({ remainingSeconds }: { remainingSeconds: number | null }) {
  if (remainingSeconds === null) return null;

  return (
    <div
      data-testid="shield-expiry-timer"
      aria-live="polite"
      className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-[var(--lavender-muted)] border border-[var(--border)] text-xs font-medium text-[#5B21B6] dark:text-[#C4B5FD]"
    >
      <Clock className="w-3.5 h-3.5" />
      <span>Result clears in {remainingSeconds}s</span>
    </div>
  );
}
