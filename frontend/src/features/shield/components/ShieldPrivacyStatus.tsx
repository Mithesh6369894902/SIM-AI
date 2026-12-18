import { CheckCircle2, Clock, Cpu, Lock, ShieldOff } from "lucide-react";

interface ShieldPrivacyStatusProps {
  backendAvailable: boolean;
  remainingSeconds: number | null;
}

export function ShieldPrivacyStatus({
  backendAvailable,
  remainingSeconds,
}: ShieldPrivacyStatusProps) {
  return (
    <div
      data-testid="shield-status-strip"
      className="flex flex-wrap items-center gap-x-5 gap-y-1.5 px-3.5 py-2 rounded-xl bg-[var(--background-secondary)] border border-[var(--border)] text-xs text-[var(--text-secondary)]"
    >
      <span className="inline-flex items-center gap-1.5">
        <Cpu className="w-3.5 h-3.5 text-[#6D28D9] dark:text-[#A78BFA]" />
        <span className="font-medium text-[var(--text-primary)]">Local Processing Only</span>
      </span>

      <span className="inline-flex items-center gap-1.5">
        <Lock className="w-3.5 h-3.5 text-[#6D28D9] dark:text-[#A78BFA]" />
        <span>App Storage Disabled</span>
      </span>

      <span className="inline-flex items-center gap-1.5">
        {backendAvailable ? (
          <CheckCircle2 className="w-3.5 h-3.5 text-[#15803D] dark:text-[#22C55E]" />
        ) : (
          <ShieldOff className="w-3.5 h-3.5 text-[#B45309] dark:text-[#F59E0B]" />
        )}
        <span>{backendAvailable ? "Privacy Engine Ready" : "Engine Offline (Fail-Closed)"}</span>
      </span>

      <span className="inline-flex items-center gap-1.5">
        <Clock className="w-3.5 h-3.5 text-[var(--text-muted)]" />
        <span>{remainingSeconds !== null ? `Auto-Clear: ${remainingSeconds}s` : "120s Auto-Expiry"}</span>
      </span>
    </div>
  );
}
