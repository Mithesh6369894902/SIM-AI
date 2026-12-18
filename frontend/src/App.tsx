import { Suspense, lazy, useCallback, useEffect, useRef, useState } from "react";
import { Download, LogIn, LogOut, Menu, WifiOff } from "lucide-react";
import { api, type AuthStatus } from "./api/client";
import { AuthGateModal } from "./components/AuthGateModal";
import { BrandLogo } from "./components/BrandLogo";
import { ErrorBoundary } from "./components/ErrorBoundary";
import { ModeSwitcher, type AppMode } from "./components/ModeSwitcher";
import { PrivacyStatus } from "./components/PrivacyStatus";
import { Sidebar } from "./components/Sidebar";
import { ThemeProvider } from "./context/ThemeContext";
import { ShieldWorkspace } from "./features/shield/ShieldWorkspace";
import { ChatPage } from "./pages/ChatPage";
const CapabilitiesPage = lazy(() =>
  import("./pages/CapabilitiesPage").then((m) => ({ default: m.CapabilitiesPage }))
);
const ContentMemoryPage = lazy(() =>
  import("./pages/ContentMemoryPage").then((m) => ({ default: m.ContentMemoryPage }))
);
const DashboardPage = lazy(() =>
  import("./pages/DashboardPage").then((m) => ({ default: m.DashboardPage }))
);
const IntentionTrackerPage = lazy(() =>
  import("./pages/IntentionTrackerPage").then((m) => ({ default: m.IntentionTrackerPage }))
);
const KnowledgeGraphPage = lazy(() =>
  import("./pages/KnowledgeGraphPage").then((m) => ({ default: m.KnowledgeGraphPage }))
);
const SettingsPage = lazy(() =>
  import("./pages/SettingsPage").then((m) => ({ default: m.SettingsPage }))
);
import type {
  Capability,
  Conversation,
  ConversationDetail,
  DashboardStats,
  HealthStatus,
  Intention,
  PageId,
  SavedContent,
} from "./types";

function SimAiApp() {
  const [mode, setMode] = useState<AppMode>("intelligence");
  const [activePage, setActivePage] = useState<PageId>("chat");
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [capabilities, setCapabilities] = useState<Capability[]>([]);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConv, setActiveConv] = useState<ConversationDetail | null>(null);
  const [searchQuery, setSearchQuery] = useState("");
  const [contents, setContents] = useState<SavedContent[]>([]);
  const [intentions, setIntentions] = useState<Intention[]>([]);
  const [dashboard, setDashboard] = useState<DashboardStats | null>(null);

  const [preselectedCapId, setPreselectedCapId] = useState<string | null>(null);
  const [prefillPrompt, setPrefillPrompt] = useState<string | null>(null);
  const [isOnline, setIsOnline] = useState<boolean>(
    typeof navigator !== "undefined" ? navigator.onLine : true
  );
  const [installPrompt, setInstallPrompt] = useState<any>(null);
  const [authStatus, setAuthStatus] = useState<AuthStatus | null>(null);
  const [authModalOpen, setAuthModalOpen] = useState(false);
  const [authSessionError, setAuthSessionError] = useState<string | null>(null);
  const [healthStatus, setHealthStatus] = useState<"checking" | "connected" | "disconnected" | "unavailable">("checking");
  const refreshSeqRef = useRef(0);

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const authErr = params.get("auth_error");
    if (authErr) {
      const messages: Record<string, string> = {
        google_cancelled: "Google sign-in was cancelled.",
        google_unavailable: "Google sign-in is not configured on this server.",
        google_invalid_state: "Google sign-in session could not be verified. Please try again.",
        google_expired_state: "Google sign-in timed out. Please try again.",
        google_invalid_token: "Google identity verification failed. Please try again.",
        account_exists_password:
          "An account with this email already exists. Please sign in with your email and password.",
        account_disabled: "This account is currently disabled.",
        google_failed: "Google sign-in could not be completed. Please try again.",
      };
      setAuthSessionError(messages[authErr] || "Authentication could not be completed.");
      setAuthModalOpen(true);
      params.delete("auth_error");
      const nextUrl = `${window.location.pathname}${params.toString() ? `?${params.toString()}` : ""}`;
      window.history.replaceState({}, "", nextUrl);
    }

    const onOnline = () => setIsOnline(true);
    const onOffline = () => setIsOnline(false);
    const onBeforeInstall = (e: Event) => {
      e.preventDefault();
      setInstallPrompt(e);
    };
    window.addEventListener("online", onOnline);
    window.addEventListener("offline", onOffline);
    window.addEventListener("beforeinstallprompt", onBeforeInstall);
    return () => {
      window.removeEventListener("online", onOnline);
      window.removeEventListener("offline", onOffline);
      window.removeEventListener("beforeinstallprompt", onBeforeInstall);
    };
  }, []);

  const refreshHealth = useCallback(async () => {
    setHealthStatus((prev) => (prev === "connected" ? prev : "checking"));
    try {
      const h = await api.getHealth();
      setHealth(h);
      setHealthStatus(h.database_connected ? "connected" : "disconnected");
    } catch {
      setHealthStatus("unavailable");
    }
  }, []);

  const refreshWorkspace = useCallback(async () => {
    const [capsRes, convsRes, contsRes, intsRes, dashRes] = await Promise.allSettled([
      api.getCapabilities(),
      api.listConversations(searchQuery || undefined),
      api.listContent(),
      api.listIntentions(),
      api.getDashboard(),
    ]);
    if (capsRes.status === "fulfilled") setCapabilities(capsRes.value);
    if (convsRes.status === "fulfilled") setConversations(convsRes.value);
    if (contsRes.status === "fulfilled") setContents(contsRes.value);
    if (intsRes.status === "fulfilled") setIntentions(intsRes.value);
    if (dashRes.status === "fulfilled") setDashboard(dashRes.value);
  }, [searchQuery]);

  const refreshAll = useCallback(async () => {
    const seq = ++refreshSeqRef.current;
    void refreshHealth();
    try {
      const auth = await api.getAuthMe();
      if (seq !== refreshSeqRef.current) return;
      setAuthStatus(auth);
      if (auth.require_auth && !auth.authenticated) {
        setAuthModalOpen(true);
        return;
      }
      setAuthModalOpen(false);
      await refreshWorkspace();
    } catch {
      // backend may still be starting or offline
    }
  }, [refreshHealth, refreshWorkspace]);

  useEffect(() => {
    if (mode === "intelligence") {
      refreshAll();
    }
  }, [mode, refreshAll]);

  const handleModeSwitch = (nextMode: AppMode) => {
    if (nextMode === mode) return;
    setMobileMenuOpen(false);
    setPreselectedCapId(null);
    setPrefillPrompt(null);
    setMode(nextMode);
  };

  const loadConversation = async (id: number) => {
    const detail = await api.getConversation(id);
    setActiveConv(detail);
  };

  const handleConversationUpdated = async (convId: number) => {
    await Promise.all([loadConversation(convId), refreshAll()]);
  };

  const handleNewChat = () => {
    setActiveConv(null);
  };

  const handleRenameConversation = async (id: number, title: string) => {
    await api.renameConversation(id, title);
    if (activeConv?.id === id) {
      setActiveConv({ ...activeConv, title });
    }
    refreshAll();
  };

  const handlePinConversation = async (id: number, isPinned: boolean) => {
    await api.pinConversation(id, isPinned);
    if (activeConv?.id === id) {
      setActiveConv({ ...activeConv, is_pinned: isPinned });
    }
    refreshAll();
  };

  const handleDeleteConversation = async (id: number) => {
    await api.deleteConversation(id);
    if (activeConv?.id === id) {
      setActiveConv(null);
    }
    refreshAll();
  };

  return (
    <div className="flex h-screen overflow-hidden bg-[var(--background)] text-[var(--text-primary)]">
      {/* Mode A Sidebar: strictly absent in Shield Mode */}
      {mode === "intelligence" && (
        <div className="hidden md:flex">
          <Sidebar
            activePage={activePage}
            onSelectPage={setActivePage}
            onOpenShield={() => handleModeSwitch("shield")}
            conversations={conversations}
            activeConversationId={activeConv?.id ?? null}
            onSelectConversation={loadConversation}
            onNewChat={handleNewChat}
            onRenameConversation={handleRenameConversation}
            onPinConversation={handlePinConversation}
            onDeleteConversation={handleDeleteConversation}
            searchQuery={searchQuery}
            onSearchChange={setSearchQuery}
            collapsed={sidebarCollapsed}
            onToggleCollapse={() => setSidebarCollapsed((c) => !c)}
          />
        </div>
      )}

      {/* Mobile Sidebar Overlay (Mode A only) */}
      {mode === "intelligence" && mobileMenuOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/40 md:hidden flex"
          onClick={() => setMobileMenuOpen(false)}
        >
          <div onClick={(e) => e.stopPropagation()} className="h-full flex">
            <Sidebar
              activePage={activePage}
              onSelectPage={(p) => {
                setActivePage(p);
                setMobileMenuOpen(false);
              }}
              onOpenShield={() => handleModeSwitch("shield")}
              conversations={conversations}
              activeConversationId={activeConv?.id ?? null}
              onSelectConversation={(id) => {
                loadConversation(id);
                setMobileMenuOpen(false);
              }}
              onNewChat={() => {
                handleNewChat();
                setMobileMenuOpen(false);
              }}
              onRenameConversation={handleRenameConversation}
              onPinConversation={handlePinConversation}
              onDeleteConversation={handleDeleteConversation}
              searchQuery={searchQuery}
              onSearchChange={setSearchQuery}
              collapsed={false}
              onToggleCollapse={() => setMobileMenuOpen(false)}
            />
          </div>
        </div>
      )}

      {/* Main Content */}
      <main className="flex-1 flex flex-col min-w-0 overflow-hidden">
        {/* Top Mode Navigation Bar */}
        <header className="flex flex-wrap items-center justify-between gap-2 px-4 sm:px-6 py-2.5 border-b border-[var(--border)] bg-[var(--background)]">
          <div className="flex items-center gap-2.5">
            {mode === "intelligence" ? (
              <button
                onClick={() => setMobileMenuOpen(true)}
                className="md:hidden p-1.5 rounded-lg text-[var(--text-secondary)] hover:bg-[var(--surface-hover)]"
                aria-label="Open navigation menu"
              >
                <Menu className="w-5 h-5" />
              </button>
            ) : (
              <BrandLogo compact size={28} />
            )}
            <ModeSwitcher mode={mode} onSwitchMode={handleModeSwitch} />
          </div>

          <div className="flex items-center gap-2">
            {installPrompt && (
              <button
                type="button"
                onClick={async () => {
                  installPrompt.prompt();
                  await installPrompt.userChoice;
                  setInstallPrompt(null);
                }}
                className="inline-flex items-center gap-1.5 rounded-lg border border-[var(--border)] bg-[var(--surface)] px-2.5 py-1 text-xs font-medium text-[var(--text-primary)] hover:bg-[var(--surface-hover)]"
              >
                <Download className="h-3.5 w-3.5 text-[#6D28D9]" />
                <span className="hidden sm:inline">Install App</span>
              </button>
            )}
            {authStatus?.authenticated && authStatus.user ? (
              <button
                type="button"
                onClick={async () => {
                  await api.logout();
                  setActiveConv(null);
                  setConversations([]);
                  setContents([]);
                  setIntentions([]);
                  setDashboard(null);
                  setAuthSessionError(null);
                  await refreshAll();
                }}
                title={`Signed in as ${authStatus.user.email}`}
                className="inline-flex items-center gap-1.5 rounded-lg border border-[var(--border)] px-2.5 py-1 text-xs font-medium text-[var(--text-secondary)] hover:bg-[var(--surface-hover)]"
              >
                <LogOut className="h-3.5 w-3.5" />
                <span className="hidden sm:inline">{authStatus.user.display_name}</span>
              </button>
            ) : (
              mode === "intelligence" && (
                <button
                  type="button"
                  onClick={() => setAuthModalOpen(true)}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-[var(--border)] px-2.5 py-1 text-xs font-medium text-[var(--text-secondary)] hover:bg-[var(--surface-hover)]"
                >
                  <LogIn className="h-3.5 w-3.5" />
                  <span className="hidden sm:inline">Sign In</span>
                </button>
              )
            )}
            <PrivacyStatus mode={mode} />
          </div>
        </header>

        {!isOnline && (
          <div className="flex items-center justify-center gap-2 border-b border-amber-200 bg-amber-50 px-4 py-1.5 text-xs text-amber-900 dark:border-amber-900/50 dark:bg-amber-950/40 dark:text-amber-200">
            <WifiOff className="h-3.5 w-3.5 shrink-0" />
            <span>
              You are offline. Cloud AI requires internet; cached UI and on-device SIM Shield remain available.
            </span>
          </div>
        )}

        <div className="flex-1 overflow-y-auto">
          <Suspense
            fallback={
              <div className="flex h-full items-center justify-center p-6 text-sm text-slate-500 dark:text-[#94A3B8]">
                Loading workspace...
              </div>
            }
          >
            {mode === "shield" ? (
              <ShieldWorkspace key="shield-workspace" onExitShield={() => handleModeSwitch("intelligence")} />
            ) : (
              <>
                {activePage === "chat" && (
                  <ChatPage
                    conversation={activeConv}
                    capabilities={capabilities}
                    health={health}
                    onConversationUpdated={handleConversationUpdated}
                    onOpenShield={() => handleModeSwitch("shield")}
                    preselectedCapabilityId={preselectedCapId}
                    prefillPrompt={prefillPrompt}
                    onClearPrefill={() => {
                      setPreselectedCapId(null);
                      setPrefillPrompt(null);
                    }}
                  />
                )}
                {activePage === "memory" && (
                  <ContentMemoryPage contents={contents} intentions={intentions} onRefresh={refreshAll} />
                )}
                {activePage === "intentions" && (
                  <IntentionTrackerPage intentions={intentions} onRefresh={refreshAll} />
                )}
                {activePage === "graph" && <KnowledgeGraphPage />}
                {activePage === "dashboard" && <DashboardPage stats={dashboard} onRefresh={refreshAll} />}
                {activePage === "capabilities" && (
                  <CapabilitiesPage
                    capabilities={capabilities}
                    onTryInChat={(cap) => {
                      setPreselectedCapId(cap.id);
                      setPrefillPrompt(cap.suggested_prompt);
                      setActivePage("chat");
                    }}
                  />
                )}
                {activePage === "settings" && (
                  <SettingsPage health={health} healthStatus={healthStatus} onRefreshAll={refreshAll} />
                )}
              </>
            )}
          </Suspense>
        </div>
      </main>

      <AuthGateModal
        open={authModalOpen && mode === "intelligence"}
        required={Boolean(authStatus?.require_auth && !authStatus?.authenticated)}
        externalError={authSessionError}
        onSuccess={async () => {
          setAuthSessionError(null);
          const me = await api.getAuthMe();
          setAuthStatus(me);
          if (me.require_auth && !me.authenticated) {
            setAuthSessionError(
              "Sign-in succeeded, but your browser did not retain the session cookie. Please allow cookies for this site and retry."
            );
            return;
          }
          setAuthModalOpen(false);
          await Promise.all([refreshHealth(), refreshWorkspace()]);
        }}
        onClose={() => {
          setAuthSessionError(null);
          setAuthModalOpen(false);
        }}
        onSwitchToShield={() => {
          setAuthSessionError(null);
          setAuthModalOpen(false);
          handleModeSwitch("shield");
        }}
      />
    </div>
  );
}

export default function App() {
  return (
    <ErrorBoundary>
      <ThemeProvider>
        <SimAiApp />
      </ThemeProvider>
    </ErrorBoundary>
  );
}
