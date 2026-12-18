export function ShieldEmblem({ size = 36 }: { size?: number }) {
  return (
    <div
      style={{ width: size, height: size }}
      className="rounded-xl bg-[var(--lavender)] border border-[var(--border)] flex items-center justify-center shrink-0"
      aria-hidden="true"
    >
      <svg width={size * 0.58} height={size * 0.58} viewBox="0 0 24 24" fill="none">
        <path
          d="M12 2.5L4.5 5.8V11.2C4.5 16.1 7.7 20.5 12 21.8C16.3 20.5 19.5 16.1 19.5 11.2V5.8L12 2.5Z"
          className="stroke-[#6D28D9] dark:stroke-[#A78BFA]"
          strokeWidth="1.9"
          strokeLinejoin="round"
        />
        <path
          d="M9.5 12.2L11.3 14L15 10"
          className="stroke-[#6D28D9] dark:stroke-[#C4B5FD]"
          strokeWidth="1.9"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
    </div>
  );
}
