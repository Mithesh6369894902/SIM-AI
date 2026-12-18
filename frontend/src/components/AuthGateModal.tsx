import { useEffect, useState, type FormEvent } from "react";
import { Eye, EyeOff, Loader2, Shield, X } from "lucide-react";
import { api, GOOGLE_AUTH_START_URL, type AuthUser } from "../api/client";
import { BrandLogo } from "./BrandLogo";

interface AuthGateModalProps {
  open: boolean;
  required: boolean;
  externalError?: string | null;
  onSuccess: (user: AuthUser) => Promise<void> | void;
  onClose?: () => void;
  onSwitchToShield?: () => void;
}

function getPasswordStrength(pw: string): { label: string; level: 0 | 1 | 2 | 3 } {
  if (!pw) return { label: "", level: 0 };
  let score = 0;
  if (pw.length >= 8) score += 1;
  if (/[A-Z]/.test(pw) && /[a-z]/.test(pw)) score += 1;
  if (/\d/.test(pw) && /[^A-Za-z0-9]/.test(pw)) score += 1;
  if (pw.length < 8 || score <= 1) return { label: "Weak", level: 1 };
  if (score === 2) return { label: "Fair", level: 2 };
  return { label: "Strong", level: 3 };
}

function GoogleMark() {
  return (
    <svg className="h-4 w-4 shrink-0" viewBox="0 0 24 24" aria-hidden="true">
      <path
        fill="#4285F4"
        d="M23.745 12.27c0-.7-.06-1.4-.19-2.07H12v4.51h6.6c-.29 1.52-1.14 2.82-2.4 3.68v3.05h3.88c2.27-2.09 3.665-5.17 3.665-9.17Z"
      />
      <path
        fill="#34A853"
        d="M12 24c3.24 0 5.95-1.08 7.93-2.91l-3.88-3.05c-1.08.72-2.45 1.16-4.05 1.16-3.12 0-5.77-2.11-6.72-4.96H1.29v3.14C3.26 21.3 7.31 24 12 24Z"
      />
      <path
        fill="#FBBC05"
        d="M5.28 14.24c-.24-.72-.38-1.49-.38-2.24s.14-1.52.38-2.24V6.62H1.29C.47 8.24 0 10.06 0 12s.47 3.76 1.29 5.38l3.99-3.14Z"
      />
      <path
        fill="#EA4335"
        d="M12 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42C17.95 1.19 15.24 0 12 0 7.31 0 3.26 2.7 1.29 6.62l3.99 3.14c.95-2.85 3.6-4.96 6.72-4.96Z"
      />
    </svg>
  );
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
  const [confirmPassword, setConfirmPassword] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [resetToken, setResetToken] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [googleEnabled, setGoogleEnabled] = useState(false);
  const [infoMsg, setInfoMsg] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!open) return;
    api
      .getGoogleAuthStatus()
      .then((s) => setGoogleEnabled(Boolean(s.enabled)))
      .catch(() => setGoogleEnabled(false));
  }, [open]);

  if (!open) return null;

  const strength = mode === "register" ? getPasswordStrength(password) : { label: "", level: 0 as const };

  const switchMode = (next: "login" | "register" | "forgot" | "reset") => {
    setError(null);
    setInfoMsg(null);
    setConfirmPassword("");
    setMode(next);
  };

  const handleGoogleSignIn = () => {
    if (!googleEnabled) {
      setError("Google sign-in is not configured on this server yet. Use email or configure GOOGLE_CLIENT_ID.");
      return;
    }
    setLoading(true);
    window.location.assign(GOOGLE_AUTH_START_URL);
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (loading) return;
    setError(null);
    setInfoMsg(null);

    const cleanEmail = email.trim().toLowerCase();
    if (mode !== "reset" && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(cleanEmail)) {
      setError("Please enter a valid email address.");
      return;
    }
    if ((mode === "register" || mode === "reset") && password.length < 8) {
      setError("Password must contain at least 8 characters.");
      return;
    }
    if (mode === "register" && password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    setLoading(true);
    try {
      if (mode === "forgot") {
        const res = await api.forgotPassword(cleanEmail);
        setInfoMsg(res.message);
        setMode("reset");
      } else if (mode === "reset") {
        await api.resetPassword(resetToken.trim(), password);
        setInfoMsg("Password updated. Please sign in with your new password.");
        setPassword("");
        setConfirmPassword("");
        setResetToken("");
        setMode("login");
      } else {
        const res =
          mode === "register"
            ? await api.register(cleanEmail, password, displayName.trim())
            : await api.login(cleanEmail, password);
        await onSuccess(res.user);
      }
    } catch (err) {
      setError((err as Error).message || "Authentication could not be completed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4 backdrop-blur-sm overflow-y-auto"
      role="dialog"
      aria-modal="true"
      aria-label="Sign in to SIM AI"
    >
      <div className="w-full max-w-md rounded-2xl border border-[#E8E6EE] dark:border-[var(--border)] bg-[#FFFFFF] dark:bg-[var(--surface)] p-6 shadow-xl my-auto">
        <div className="flex items-center justify-between mb-4">
          <BrandLogo />
          {!required && onClose && (
            <button
              type="button"
              onClick={onClose}
              aria-label="Close sign in"
              className="rounded-lg p-1.5 text-[var(--text-secondary)] hover:bg-[#F6F5FA] dark:hover:bg-[var(--surface-hover)] focus:outline-none focus:ring-2 focus:ring-[#6D28D9]"
            >
              <X className="h-4 w-4" />
            </button>
          )}
        </div>

        <h2 className="text-xl font-semibold tracking-tight text-[#1C1925] dark:text-[var(--text-primary)]">
          {mode === "login"
            ? "Welcome back"
            : mode === "register"
            ? "Create your account"
            : mode === "forgot"
            ? "Reset your password"
            : "Enter reset token"}
        </h2>
        <p className="mt-1 text-xs text-[var(--text-secondary)]">
          {mode === "login"
            ? "Sign in to access your private conversations, saved knowledge, and goals."
            : mode === "register"
            ? "Create a personal SIM AI workspace isolated to your account."
            : "Enter your email or single-use token to recover your account."}
        </p>

        {(mode === "login" || mode === "register") && (
          <div className="mt-4">
            <button
              type="button"
              onClick={handleGoogleSignIn}
              disabled={loading}
              data-testid="google-signin-button"
              className="w-full flex items-center justify-center gap-2.5 rounded-xl border border-[#E8E6EE] dark:border-[var(--border)] bg-[#FFFFFF] dark:bg-[var(--background)] px-4 py-2.5 text-sm font-medium text-[#1C1925] dark:text-[var(--text-primary)] hover:bg-[#F6F5FA] dark:hover:bg-[var(--surface-hover)] focus:outline-none focus:ring-2 focus:ring-[#6D28D9] disabled:opacity-60 transition-colors"
            >
              <GoogleMark />
              <span>Continue with Google</span>
            </button>

            <div className="relative my-4 flex items-center">
              <div className="flex-grow border-t border-[#E8E6EE] dark:border-[var(--border)]" />
              <span className="mx-3 shrink-0 text-[11px] uppercase tracking-wider text-[var(--text-secondary)]">
                {mode === "login" ? "or continue with email" : "or register with email"}
              </span>
              <div className="flex-grow border-t border-[#E8E6EE] dark:border-[var(--border)]" />
            </div>
          </div>
        )}

        {infoMsg && (
          <div className="mt-3 rounded-xl border border-[#DDD6FE] bg-[#EDE9FE]/60 px-3 py-2 text-xs text-[#4C1D95] dark:border-purple-900/50 dark:bg-purple-950/40 dark:text-purple-200">
            {infoMsg}
          </div>
        )}

        {(error || externalError) && (
          <div
            role="alert"
            className="mt-3 rounded-xl border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-700 dark:border-red-900/50 dark:bg-red-950/40 dark:text-red-300"
          >
            {error || externalError}
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-3 space-y-3" noValidate>
          {mode === "register" && (
            <div>
              <label htmlFor="auth-name" className="block text-xs font-medium text-[var(--text-secondary)] mb-1">
                Full name
              </label>
              <input
                id="auth-name"
                type="text"
                autoComplete="name"
                value={displayName}
                onChange={(e) => setDisplayName(e.target.value)}
                placeholder="Your full name"
                className="w-full rounded-xl border border-[#E8E6EE] dark:border-[var(--border)] bg-[#F6F5FA]/60 dark:bg-[var(--background)] px-3 py-2 text-sm text-[#1C1925] dark:text-[var(--text-primary)] focus:border-[#6D28D9] focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/20"
              />
            </div>
          )}

          {mode === "reset" ? (
            <div>
              <label htmlFor="auth-reset-token" className="block text-xs font-medium text-[var(--text-secondary)] mb-1">
                Reset Token
              </label>
              <input
                id="auth-reset-token"
                type="text"
                required
                value={resetToken}
                onChange={(e) => setResetToken(e.target.value)}
                placeholder="Paste your single-use reset token"
                className="w-full rounded-xl border border-[#E8E6EE] dark:border-[var(--border)] bg-[#F6F5FA]/60 dark:bg-[var(--background)] px-3 py-2 text-sm text-[#1C1925] dark:text-[var(--text-primary)] focus:border-[#6D28D9] focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/20"
              />
            </div>
          ) : (
            <div>
              <label htmlFor="auth-email" className="block text-xs font-medium text-[var(--text-secondary)] mb-1">
                Email address
              </label>
              <input
                id="auth-email"
                type="email"
                required
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@example.com"
                className="w-full rounded-xl border border-[#E8E6EE] dark:border-[var(--border)] bg-[#F6F5FA]/60 dark:bg-[var(--background)] px-3 py-2 text-sm text-[#1C1925] dark:text-[var(--text-primary)] focus:border-[#6D28D9] focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/20"
              />
            </div>
          )}

          {mode !== "forgot" && (
            <div>
              <label htmlFor="auth-password" className="block text-xs font-medium text-[var(--text-secondary)] mb-1">
                {mode === "reset" ? "New password (min. 8 characters)" : "Password"}
              </label>
              <div className="relative">
                <input
                  id="auth-password"
                  type={showPassword ? "text" : "password"}
                  required
                  minLength={mode === "register" || mode === "reset" ? 8 : 1}
                  autoComplete={mode === "login" ? "current-password" : "new-password"}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full rounded-xl border border-[#E8E6EE] dark:border-[var(--border)] bg-[#F6F5FA]/60 dark:bg-[var(--background)] px-3 py-2 pr-10 text-sm text-[#1C1925] dark:text-[var(--text-primary)] focus:border-[#6D28D9] focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/20"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword((v) => !v)}
                  aria-label={showPassword ? "Hide password" : "Show password"}
                  className="absolute right-2.5 top-1/2 -translate-y-1/2 text-[var(--text-secondary)] hover:text-[var(--text-primary)] p-1"
                >
                  {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                </button>
              </div>
              {mode === "register" && strength.label && (
                <div className="mt-1.5 flex items-center gap-2 text-[11px]">
                  <div className="flex flex-1 gap-1">
                    {[1, 2, 3].map((step) => (
                      <span
                        key={step}
                        className={`h-1 flex-1 rounded-full ${
                          strength.level >= step
                            ? strength.level === 1
                              ? "bg-amber-500"
                              : strength.level === 2
                              ? "bg-purple-400"
                              : "bg-[#6D28D9]"
                            : "bg-[#E8E6EE] dark:bg-[var(--border)]"
                        }`}
                      />
                    ))}
                  </div>
                  <span className="text-[var(--text-secondary)]">{strength.label}</span>
                </div>
              )}
            </div>
          )}

          {mode === "register" && (
            <div>
              <label htmlFor="auth-confirm-password" className="block text-xs font-medium text-[var(--text-secondary)] mb-1">
                Confirm password
              </label>
              <input
                id="auth-confirm-password"
                type={showPassword ? "text" : "password"}
                required
                autoComplete="new-password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full rounded-xl border border-[#E8E6EE] dark:border-[var(--border)] bg-[#F6F5FA]/60 dark:bg-[var(--background)] px-3 py-2 text-sm text-[#1C1925] dark:text-[var(--text-primary)] focus:border-[#6D28D9] focus:outline-none focus:ring-2 focus:ring-[#6D28D9]/20"
              />
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full inline-flex items-center justify-center gap-2 rounded-xl bg-[#6D28D9] px-4 py-2.5 text-sm font-medium text-white hover:bg-[#5B21B6] focus:outline-none focus:ring-2 focus:ring-[#6D28D9] focus:ring-offset-2 disabled:opacity-60 transition-colors"
          >
            {loading && <Loader2 className="h-4 w-4 animate-spin" />}
            <span>
              {loading
                ? "Please wait..."
                : mode === "login"
                ? "Sign In"
                : mode === "register"
                ? "Create Account"
                : mode === "forgot"
                ? "Send Reset Instructions"
                : "Update Password"}
            </span>
          </button>
        </form>

        <div className="mt-4 flex flex-wrap items-center justify-between gap-2 text-xs text-[var(--text-secondary)]">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => switchMode(mode === "login" ? "register" : "login")}
              className="font-medium text-[#6D28D9] hover:underline dark:text-[#A78BFA]"
            >
              {mode === "login" ? "Create Account" : "Already have an account? Sign in"}
            </button>
            {mode === "login" && (
              <button type="button" onClick={() => switchMode("forgot")} className="hover:underline">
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
