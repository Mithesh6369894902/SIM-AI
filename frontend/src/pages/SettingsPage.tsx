import { useEffect, useState } from "react";
import { CheckCircle2, Cloud, Cpu, RefreshCw, Save, Sparkles, Trash2 } from "lucide-react";
import { api } from "../api/client";
import { useTheme } from "../context/ThemeContext";
import type { AppSettings, HealthStatus, ProviderStatus, ProviderTestResult } from "../types";

interface SettingsPageProps {
  health: HealthStatus | null;
  healthStatus?: "checking" | "connected" | "disconnected" | "unavailable";
  onRefreshAll: () => void;
}

export function SettingsPage({ health, healthStatus, onRefreshAll }: SettingsPageProps) {
  const { theme, toggleTheme } = useTheme();
  const [displayName, setDisplayName] = useState(
    () => (typeof window !== "undefined" && localStorage.getItem("sim_display_name")) || ""
  );
  const [settings, setSettings] = useState<AppSettings>({
    ollama_base_url: "http://localhost:11434",
    default_model: "qwen2.5:3b",
    temperature: 0.3,
    top_k_memory: 5,
    external_api_enabled: false,
  });
  const [providerStatus, setProviderStatus] = useState<ProviderStatus | null>(null);
  const [testResult, setTestResult] = useState<ProviderTestResult | null>(null);
  const [testingProvider, setTestingProvider] = useState<string | null>(null);
  const [savedNotice, setSavedNotice] = useState<string | null>(null);

  useEffect(() => {
    api.getSettings().then(setSettings).catch(() => {});
    api.getProviderStatus().then(setProviderStatus).catch(() => {});
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    localStorage.setItem("sim_display_name", displayName.trim());
    await api.updateSettings(settings);
    setSavedNotice("Settings saved.");
    onRefreshAll();
    setTimeout(() => setSavedNotice(null), 2000);
  };

  const handleTestProvider = async (provider: "local" | "cloud") => {
    setTestingProvider(provider);
    try {
      const res = await api.testProviderConnection(provider);
      setTestResult(res);
    } catch (err) {
      setTestResult({
        provider,
        connected: false,
        model: provider === "cloud" ? providerStatus?.gemini_model || "gemini-3.1-flash-lite" : settings.default_model,
        error: (err as Error).message,
        latency_ms: 0,
      });
    } finally {
      setTestingProvider(null);
    }
  };

  return (
    <div className="p-6 sm:p-8 max-w-3xl mx-auto space-y-6">
      <div>
        <h1 className="font-display text-2xl sm:text-[28px] font-semibold text-[var(--text-primary)]">
          Settings
        </h1>
        <p className="text-sm text-[var(--text-secondary)]">
          Appearance, AI providers, privacy boundaries, and local environment status.
        </p>
      </div>

      {/* Appearance & Personalization */}
      <section className="rounded-xl border border-[var(--border)] bg-[var(--surface)] divide-y divide-[var(--border)]">
        <div className="px-5 py-3.5 text-sm font-semibold text-[var(--text-primary)]">Appearance</div>
        <div className="px-5 py-4 flex flex-wrap items-center justify-between gap-3 text-xs">
          <div>
            <div className="font-medium text-[var(--text-primary)]">Theme</div>
            <div className="text-[var(--text-secondary)]">
              {theme === "light" ? "Royal Purple & Pearl White (Default)" : "Charcoal & Purple Dark"}
            </div>
          </div>
          <button
            type="button"
            onClick={toggleTheme}
            className="px-3.5 py-2 rounded-lg border border-[var(--border)] bg-[var(--background-secondary)] hover:border-[#8B5CF6] text-xs font-medium text-[var(--text-primary)]"
          >
            Switch to {theme === "light" ? "Dark" : "Light"} Theme
          </button>
        </div>
        <div className="px-5 py-4 flex flex-wrap items-center justify-between gap-3 text-xs">
          <div>
            <div className="font-medium text-[var(--text-primary)]">Greeting Name (Optional)</div>
            <div className="text-[var(--text-secondary)]">Used locally for the welcome greeting.</div>
          </div>
          <input
            value={displayName}
            onChange={(e) => setDisplayName(e.target.value)}
            placeholder="Optional display name"
            className="px-3 py-1.5 rounded-lg bg-[var(--background-secondary)] border border-[var(--border)] text-xs text-[var(--text-primary)] focus:outline-none focus:border-[#8B5CF6]"
          />
        </div>
      </section>

      {/* AI Providers & Privacy */}
      <section
        data-testid="settings-providers-card"
        className="rounded-xl border border-[var(--border)] bg-[var(--surface)] divide-y divide-[var(--border)] text-xs"
      >
        <div className="px-5 py-3.5 text-sm font-semibold text-[var(--text-primary)]">
          AI Providers &amp; Privacy
        </div>
        <div className="px-5 py-4 grid grid-cols-1 sm:grid-cols-2 gap-3 text-[var(--text-secondary)]">
          <div>
            <strong className="text-[var(--text-primary)]">Default Provider:</strong>{" "}
            {providerStatus?.default_provider === "cloud" ? "SIM Cloud (Gemini)" : "SIM Local (Ollama)"}
          </div>
          <div>
            <strong className="text-[var(--text-primary)]">Local Model:</strong>{" "}
            {providerStatus?.ollama_model || health?.ollama_model || "qwen2.5:3b"} (
            {providerStatus?.ollama_connected ? "Available" : "Offline"})
          </div>
          <div>
            <strong className="text-[var(--text-primary)]">Cloud Enabled:</strong>{" "}
            {providerStatus?.cloud_enabled ? "Yes (SIM_CLOUD_ENABLED=true)" : "No (Local-first)"}
          </div>
          <div>
            <strong className="text-[var(--text-primary)]">Gemini API Key:</strong>{" "}
            {providerStatus?.gemini_configured ? "Configured (hidden)" : "Not configured"}
          </div>
          <div>
            <strong className="text-[var(--text-primary)]">Cloud Model:</strong>{" "}
            {providerStatus?.gemini_model || "gemini-3.1-flash-lite"}
          </div>
          <div>
            <strong className="text-[var(--text-primary)]">SIM Shield Policy:</strong> Local Processing Only
          </div>
        </div>
        <div className="px-5 py-4 space-y-3">
          <p className="text-[11px] text-[var(--text-secondary)] leading-relaxed">
            {providerStatus?.privacy_disclosure ||
              "API keys are stored only in backend/.env and never sent to the browser. SIM Shield never uses cloud providers."}
          </p>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              disabled={testingProvider !== null}
              onClick={() => handleTestProvider("local")}
              className="px-3 py-1.5 rounded-lg border border-[var(--border)] bg-[var(--background-secondary)] hover:border-[#6D28D9] text-xs font-medium inline-flex items-center gap-1.5 text-[var(--text-primary)]"
            >
              <Cpu className="w-3.5 h-3.5 text-[#6D28D9] dark:text-[#A78BFA]" />
              <span>{testingProvider === "local" ? "Testing Local..." : "Test Local Connection"}</span>
            </button>
            <button
              type="button"
              disabled={testingProvider !== null}
              onClick={() => handleTestProvider("cloud")}
              className="px-3 py-1.5 rounded-lg border border-[var(--border)] bg-[var(--background-secondary)] hover:border-[#6D28D9] text-xs font-medium inline-flex items-center gap-1.5 text-[var(--text-primary)]"
            >
              <Cloud className="w-3.5 h-3.5 text-[#6D28D9] dark:text-[#A78BFA]" />
              <span>{testingProvider === "cloud" ? "Testing Cloud..." : "Test Cloud Connection"}</span>
            </button>
          </div>
          {testResult && (
            <div
              data-testid="provider-test-result"
              className={`p-2.5 rounded-lg border text-[11px] flex items-center gap-2 ${
                testResult.connected
                  ? "bg-[var(--lavender-muted)] border-[var(--border)] text-[#5B21B6] dark:text-[#C4B5FD]"
                  : "bg-[#B45309]/10 border-[#B45309]/25 text-[#B45309] dark:text-[#F59E0B]"
              }`}
            >
              <RefreshCw className="w-3.5 h-3.5 shrink-0" />
              <span>
                <strong>{testResult.provider === "cloud" ? "SIM Cloud" : "SIM Local"}</strong> ({testResult.model}):{" "}
                {testResult.connected ? `Connected (${testResult.latency_ms} ms)` : testResult.error || "Unavailable"}
              </span>
            </div>
          )}
        </div>
      </section>

      {/* Local AI Form */}
      <form
        onSubmit={handleSave}
        className="rounded-xl border border-[var(--border)] bg-[var(--surface)] p-5 space-y-4"
      >
        <div className="text-sm font-semibold text-[var(--text-primary)]">Local AI Configuration</div>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div>
            <label className="block text-xs text-[var(--text-secondary)] mb-1">Ollama Base URL</label>
            <input
              value={settings.ollama_base_url}
              onChange={(e) => setSettings({ ...settings, ollama_base_url: e.target.value })}
              className="w-full px-3 py-2 rounded-lg bg-[var(--background-secondary)] border border-[var(--border)] text-sm text-[var(--text-primary)] focus:outline-none focus:border-[#8B5CF6]"
            />
          </div>
          <div>
            <label className="block text-xs text-[var(--text-secondary)] mb-1">Model Name</label>
            <input
              value={settings.default_model}
              onChange={(e) => setSettings({ ...settings, default_model: e.target.value })}
              className="w-full px-3 py-2 rounded-lg bg-[var(--background-secondary)] border border-[var(--border)] text-sm text-[var(--text-primary)] focus:outline-none focus:border-[#8B5CF6]"
            />
          </div>
          <div>
            <label className="block text-xs text-[var(--text-secondary)] mb-1">
              Temperature ({settings.temperature})
            </label>
            <input
              type="range"
              min="0"
              max="1"
              step="0.1"
              value={settings.temperature}
              onChange={(e) => setSettings({ ...settings, temperature: Number(e.target.value) })}
              className="w-full accent-[#6D28D9]"
            />
          </div>
          <div>
            <label className="block text-xs text-[var(--text-secondary)] mb-1">Top-K Semantic Retrieval</label>
            <input
              type="number"
              min={1}
              max={20}
              value={settings.top_k_memory}
              onChange={(e) => setSettings({ ...settings, top_k_memory: Number(e.target.value) })}
              className="w-full px-3 py-2 rounded-lg bg-[var(--background-secondary)] border border-[var(--border)] text-sm text-[var(--text-primary)] focus:outline-none focus:border-[#8B5CF6]"
            />
          </div>
        </div>

        <div className="flex items-center justify-between pt-1">
          {savedNotice ? (
            <div className="text-xs text-[#15803D] dark:text-[#22C55E] flex items-center gap-1">
              <CheckCircle2 className="w-3.5 h-3.5" />
              <span>{savedNotice}</span>
            </div>
          ) : (
            <span />
          )}
          <button
            type="submit"
            className="px-4 py-2 rounded-lg bg-[#6D28D9] hover:bg-[#5B21B6] text-white text-xs font-medium flex items-center gap-1.5 transition-colors"
          >
            <Save className="w-3.5 h-3.5" />
            <span>Save Settings</span>
          </button>
        </div>
      </form>

      {/* Application Info & Demo Controls */}
      <section className="rounded-xl border border-[var(--border)] bg-[var(--surface)] p-5 space-y-3 text-xs">
        <div className="text-sm font-semibold text-[var(--text-primary)]">Application Information &amp; Demo</div>
        <div className="text-[var(--text-secondary)] space-y-1">
          <div>
            <strong className="text-[var(--text-primary)]">Database:</strong>{" "}
            {healthStatus === "checking"
              ? "Checking connection..."
              : healthStatus === "unavailable"
              ? "Unavailable"
              : health?.database_connected
              ? `Connected (${health.database_type || "Database"})`
              : healthStatus === "disconnected" || health?.database_connected === false
              ? "Disconnected"
              : "Unavailable"}
          </div>
          <div>
            <strong className="text-[var(--text-primary)]">Semantic Embeddings:</strong>{" "}
            {health?.embedding_backend || "Unknown"}
          </div>
        </div>
        <div className="flex flex-wrap gap-2 pt-1">
          <button
            type="button"
            onClick={async () => {
              await api.loadDemo();
              onRefreshAll();
            }}
            className="px-3.5 py-2 rounded-lg bg-[#6D28D9] hover:bg-[#5B21B6] text-white text-xs font-medium flex items-center gap-1.5"
          >
            <Sparkles className="w-3.5 h-3.5" />
            <span>Load Demo Dataset</span>
          </button>
          <button
            type="button"
            onClick={async () => {
              await api.clearDemo();
              onRefreshAll();
            }}
            className="px-3.5 py-2 rounded-lg border border-[var(--border)] bg-[var(--background-secondary)] hover:text-[#C62828] text-[var(--text-secondary)] text-xs font-medium flex items-center gap-1.5"
          >
            <Trash2 className="w-3.5 h-3.5" />
            <span>Clear Demo Dataset</span>
          </button>
        </div>
      </section>
    </div>
  );
}
