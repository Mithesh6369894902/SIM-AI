export function AssistantAvatar({ size = 28 }: { size?: number }) {
  return (
    <div
      style={{ width: size, height: size }}
      className="rounded-lg bg-[var(--lavender-muted)] border border-[var(--border)] flex items-center justify-center shrink-0"
      aria-hidden="true"
    >
      <svg width={size * 0.62} height={size * 0.62} viewBox="0 0 24 24" fill="none">
        <path
          d="M16.5 7.5H10C8.343 7.5 7 8.843 7 10.5C7 12.157 8.343 13.5 10 13.5H14C15.657 13.5 17 14.843 17 16.5C17 18.157 15.657 19.5 14 19.5H7.5"
          className="stroke-[#6D28D9] dark:stroke-[#A78BFA]"
          strokeWidth="2.2"
          strokeLinecap="round"
        />
      </svg>
    </div>
  );
}
