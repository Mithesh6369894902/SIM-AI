import { useState, type FormEvent } from "react";
import { Shield, X } from "lucide-react";
import { api, type AuthUser } from "../api/client";
import { BrandLogo } from "./BrandLogo";

interface AuthGateModalProps {
  open: boolean;
  required: boolean;
  externalError?: string | null;
  onSuccess: (user: AuthUser) => Promise<void> | void;
  onClose?: () => void;
  onSwitchToShield?: () => void;
}

export function AuthGateModal({
  open,
  required,
  externalError,
  onSuccess,
  onClose,
  onSwitchToShield,
}: AuthGateModalProps) {
  const [mode, setMode] = useState<"login" | "register" | "forgot" | "reset">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [resetToken, setResetToken] = useState("");
  const [infoMsg, setInfoMsg] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (!open) return null;

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setInfoMsg(null);
    setLoading(true);
    try {
      if (mode === "forgot") {
        const res = await api.forgotPassword(email.trim());
        setInfoMsg(res.message);
        setMode("reset");
      } else if (mode === "reset") {
        await api.resetPassword(resetToken.trim(), password);
        setInfoMsg("Password updated. Please sign in with your new password.");
        setPassword("");
        setResetToken("");
        setMode("login");
      } else {
        const res =
          mode === "register"
            ? await api.register(email.trim(), password, displayName.trim())
            : await api.login(email.trim(), password);
        await onSuccess(res.user);
      }
    } catch (err) {
      setError((err as Error).message || "Authentication failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4 backdrop-blur-sm"
      role="dialog"
      aria-modal="true"
      aria-label="Sign in to SIM AI"
    >
      <div className="w-full max-w-md rounded-2xl border border-[var(--border)] bg-[var(--surface)] p-6 shadow-xl">
        <div className="flex items-center justify-between mb-4">
          <BrandLogo />
          {!required && onClose && (
            <button
              type="button"
              onClick={onClose}
              aria-label="Close sign in"
              className="rounded-lg p-1.5 text-[var(--text-secondary)] hover:bg-[var(--surface-hover)]"
            >
              <X className="h-4 w-4" />
            </button>
          )}
        </div>

        <h2 className="text-lg font-semibold text-[var(--text-primary)]">
          {mode === "login"
            ? "Sign in to your workspace"
            : mode === "register"
            ? "Create your SIM AI account"
            : mode === "forgot"
            ? "Reset your password"
            : "Enter reset token"}
        </h2>
        <p className="mt-1 text-xs text-[var(--text-secondary)]">
          Your conversations, saved content, and goals stay isolated to your account.
        </p>

        {infoMsg && (
          <div className="mt-3 rounded-lg border border-purple-200 bg-purple-50 px-3 py-2 text-xs text-purple-800 dark:border-purple-900/50 dark:bg-purple-950/40 dark:text-purple-200">
            {infoMsg}
          </div>
        )}

        {(error || externalError) && (
          <div className="mt-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-700 dark:border-red-900/50 dark:bg-red-950/40 dark:text-red-300">
            {error || externalError}
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-4 space-y-3">
          {mode === "register" && (
            <div>
              <label className="block text-xs font-medium text-[var(--text-secondary)] mb-1">
                Name (optional)
              </label>
              <input
                type="text"
                value={displayName}
                onChange={(e) => setDisplayName(e.target.value)}
                placeholder="Your name"
                className="w-full rounded-xl border border-[var(--border)] bg-[var(--background)] px-3 py-2 text-sm text-[var(--text-primary)] focus:border-[#6D28D9] focus:outline-none"
              />
            </div>
          )}

          {mode === "reset" ? (
            <div>
              <label className="block text-xs font-medium text-[var(--text-secondary)] mb-1">
                Reset Token
              </label>
              <input
                type="text"
                required
                value={resetToken}
                onChange={(e) => setResetToken(e.target.value)}
                placeholder="Paste your single-use reset token"
                className="w-full rounded-xl border border-[var(--border)] bg-[var(--background)] px-3 py-2 text-sm text-[var(--text-primary)] focus:border-[#6D28D9] focus:outline-none"
              />
            </div>
          ) : (
            <div>
              <label className="block text-xs font-medium text-[var(--text-secondary)] mb-1">
                Email
              </label>
              <input
                type="email"
                required
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@example.com"
                className="w-full rounded-xl border border-[var(--border)] bg-[var(--background)] px-3 py-2 text-sm text-[var(--text-primary)] focus:border-[#6D28D9] focus:outline-none"
              />
            </div>
          )}

          {mode !== "forgot" && (
            <div>
              <label className="block text-xs font-medium text-[var(--text-secondary)] mb-1">
                {mode === "reset" ? "New Password (min. 8 characters)" : "Password"}
                {mode === "register" && " (min. 8 characters)"}
              </label>
              <input
                type="password"
                required
                minLength={mode === "register" || mode === "reset" ? 8 : 1}
                autoComplete={mode === "login" ? "current-password" : "new-password"}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full rounded-xl border border-[var(--border)] bg-[var(--background)] px-3 py-2 text-sm text-[var(--text-primary)] focus:border-[#6D28D9] focus:outline-none"
              />
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-xl bg-[#6D28D9] px-4 py-2.5 text-sm font-medium text-white hover:bg-[#5B21B6] disabled:opacity-60 transition-colors"
          >
            {loading
              ? "Please wait..."
              : mode === "login"
              ? "Sign In"
              : mode === "register"
              ? "Create Account"
              : mode === "forgot"
              ? "Send Reset Instructions"
              : "Update Password"}
          </button>
        </form>

        <div className="mt-4 flex flex-wrap items-center justify-between gap-2 text-xs text-[var(--text-secondary)]">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => {
                setError(null);
                setInfoMsg(null);
                setMode(mode === "login" ? "register" : "login");
              }}
              className="font-medium text-[#6D28D9] hover:underline dark:text-[#A78BFA]"
            >
              {mode === "login" ? "Need an account? Register" : "Back to Sign in"}
            </button>
            {mode === "login" && (
              <button
                type="button"
                onClick={() => {
                  setError(null);
                  setInfoMsg(null);
                  setMode("forgot");
                }}
                className="hover:underline"
              >
                Forgot password?
              </button>
            )}
          </div>

          {onSwitchToShield && (
            <button
              type="button"
              onClick={onSwitchToShield}
              className="inline-flex items-center gap-1 font-medium text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
            >
              <Shield className="h-3.5 w-3.5 text-[#6D28D9]" />
              Use SIM Shield (On-Device)
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
