import type { HealthStatus } from "../types";

export function ConnectionStatus({ health }: { health: HealthStatus | null }) {
  const connected = Boolean(health?.ollama_connected);
  return (
    <div
      data-testid="connection-status"
      className="inline-flex items-center gap-2 text-[11px] text-slate-500 dark:text-[#94A3B8] min-w-0"
      title={connected ? `Connected to local Ollama (${health?.ollama_model})` : "Local Ollama is offline"}
    >
      <span
        className={`w-2 h-2 rounded-full shrink-0 ${
          connected ? "bg-[#14B8A6]" : "bg-[#F59E0B]"
        }`}
      />
      <span className="truncate">
        {connected ? `Ollama · ${health?.ollama_model}` : "Ollama Offline"}
      </span>
    </div>
  );
}
