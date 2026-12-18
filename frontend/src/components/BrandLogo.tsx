interface BrandLogoProps {
  compact?: boolean;
  size?: number;
}

export function BrandLogo({ compact = false, size = 30 }: BrandLogoProps) {
  return (
    <div className="flex items-center gap-2.5 select-none">
      <svg
        width={size}
        height={size}
        viewBox="0 0 32 32"
        fill="none"
        aria-hidden="true"
        className="shrink-0"
      >
        <rect width="32" height="32" rx="8" className="fill-[#6D28D9] dark:fill-[#7C3AED]" />
        <path
          d="M21 10.5H13.5C11.567 10.5 10 12.067 10 14C10 15.933 11.567 17.5 13.5 17.5H18.5C20.433 17.5 22 19.067 22 21C22 22.933 20.433 24.5 18.5 24.5H10.5"
          stroke="#FFFFFF"
          strokeWidth="2.4"
          strokeLinecap="round"
        />
        <path
          d="M11.5 7.25H20"
          stroke="#DDD6FE"
          strokeWidth="1.8"
          strokeLinecap="round"
        />
      </svg>

      {!compact && (
        <span className="font-display text-[15px] font-semibold tracking-tight text-[var(--text-primary)] leading-none">
          SIM <span className="text-[#6D28D9] dark:text-[#A78BFA]">AI</span>
        </span>
      )}
    </div>
  );
}
