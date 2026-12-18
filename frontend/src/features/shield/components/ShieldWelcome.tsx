import { ShieldEmblem } from "../../../components/ShieldEmblem";

export function ShieldWelcome() {
  return (
    <div className="flex items-start gap-3.5">
      <ShieldEmblem size={40} />
      <div className="space-y-1">
        <h1 className="font-display text-xl sm:text-2xl font-semibold tracking-tight text-[var(--text-primary)]">
          A little more clarity. A little more control.
        </h1>
        <p className="text-[13.5px] sm:text-sm text-[var(--text-secondary)] max-w-2xl leading-relaxed">
          Share what happened at your own pace. We&apos;ll help you understand the situation and consider your options.
        </p>
      </div>
    </div>
  );
}
