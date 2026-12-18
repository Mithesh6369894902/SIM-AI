import { Suspense, lazy, useCallback, useEffect, useState } from "react";
import { Menu } from "lucide-react";
import { api } from "./api/client";
import { BrandLogo } from "./components/BrandLogo";
import { ErrorBoundary } from "./components/ErrorBoundary";
import { ModeSwitcher, type AppMode } from "./components/ModeSwitcher";
import { PrivacyStatus } from "./components/PrivacyStatus";
import { Sidebar } from "./components/Sidebar";
import { ThemeProvider } from "./context/ThemeContext";
import { ChatPage } from "./pages/ChatPage";

const ShieldWorkspace = lazy(() =>
  import("./features/shield/ShieldWorkspace").then((m) => ({ default: m.ShieldWorkspace }))
);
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

  const refreshAll = useCallback(async () => {
    try {
      const [h, caps, convs, conts, ints, dash] = await Promise.all([
        api.getHealth(),
        api.getCapabilities(),
        api.listConversations(searchQuery || undefined),
        api.listContent(),
        api.listIntentions(),
        api.getDashboard(),
      ]);
      setHealth(h);
      setCapabilities(caps);
      setConversations(convs);
      setContents(conts);
      setIntentions(ints);
      setDashboard(dash);
    } catch {
      // backend may still be starting
    }
  }, [searchQuery]);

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
            <PrivacyStatus mode={mode} />
          </div>
        </header>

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
                {activePage === "settings" && <SettingsPage health={health} onRefreshAll={refreshAll} />}
              </>
            )}
          </Suspense>
        </div>
      </main>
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
