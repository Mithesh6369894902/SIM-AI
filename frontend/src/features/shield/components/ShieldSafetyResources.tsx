import { LifeBuoy, PhoneCall } from "lucide-react";

export function ShieldSafetyResources() {
  return (
    <aside
      aria-label="Safety guidance"
      className="rounded-2xl border border-[var(--border)] bg-[var(--surface)] p-5 space-y-4"
    >
      <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#6D28D9] dark:text-[#A78BFA]">
        <LifeBuoy className="w-4 h-4 shrink-0" />
        <span>Support &amp; Options</span>
      </div>

      <div className="space-y-1.5">
        <h2 className="text-sm font-semibold text-[var(--text-primary)]">
          You owe no one a reply.
        </h2>
        <p className="text-xs text-[var(--text-secondary)] leading-relaxed">
          If you are in immediate physical danger, move to a safer place if possible and contact local emergency services.
          Use a trusted device if yours may be monitored.
        </p>
      </div>

      <hr className="border-[var(--border)]" />

      <div className="space-y-1.5">
        <h3 className="text-xs font-semibold text-[var(--text-primary)]">
          If someone threatens or blackmails you
        </h3>
        <ul className="text-xs text-[var(--text-secondary)] space-y-1.5 list-disc pl-4 leading-relaxed">
          <li>Do not pay or send additional images or personal details.</li>
          <li>Stop engaging; if safe, preserve account names, dates, and URLs before blocking.</li>
          <li>Never copy or forward intimate images involving minors.</li>
          <li>Reach out to someone you trust for support.</li>
        </ul>
      </div>

      <div className="p-3 rounded-xl bg-[var(--lavender-muted)] border border-[var(--border)] flex items-start gap-2.5 text-xs">
        <PhoneCall className="w-4 h-4 text-[#6D28D9] dark:text-[#A78BFA] shrink-0 mt-0.5" />
        <div className="text-[var(--text-secondary)]">
          In India, cyber harassment and online abuse can be reported at{" "}
          <span className="font-semibold text-[var(--text-primary)]">cybercrime.gov.in</span>{" "}
          or helpline <span className="font-semibold text-[var(--text-primary)]">1930</span>.
        </div>
      </div>
    </aside>
  );
}
