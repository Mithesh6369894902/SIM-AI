import { Info, Shield } from "lucide-react";

export function ShieldPrivacyBanner() {
  return (
    <div
      data-testid="shield-privacy-banner"
      className="rounded-xl border border-[var(--border)] bg-[var(--lavender-muted)] px-4 py-3 space-y-1.5"
    >
      <div className="flex items-center gap-2 text-xs font-medium text-[#5B21B6] dark:text-[#C4B5FD]">
        <Shield className="w-3.5 h-3.5 shrink-0" />
        <span>Temporary Private Workspace — Isolated from Standard History &amp; Cloud AI</span>
      </div>
      <details className="text-xs text-[var(--text-secondary)]">
        <summary className="cursor-pointer inline-flex items-center gap-1.5 font-medium text-[var(--text-primary)] hover:text-[#6D28D9] dark:hover:text-[#A78BFA]">
          <Info className="w-3.5 h-3.5" />
          <span>Privacy scope &amp; honest device limitations</span>
        </summary>
        <p className="mt-1.5 leading-relaxed">
          Shield creates no conversation database entries, no saved chat history, and no browser storage records.
          Clearing removes application references only—it cannot guarantee erasure from operating system memory,
          clipboard history, browser extensions, or original files stored on your device.
        </p>
      </details>
    </div>
  );
}
