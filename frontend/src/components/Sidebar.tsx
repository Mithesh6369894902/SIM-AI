import { useMemo, useState } from "react";
import {
  Activity,
  BookmarkCheck,
  Check,
  GitBranch,
  Layers,
  MessageSquare,
  Moon,
  PanelLeftClose,
  PanelLeftOpen,
  Pencil,
  Pin,
  PinOff,
  Plus,
  Search,
  Settings,
  Shield,
  Sun,
  Target,
  Trash2,
  X,
} from "lucide-react";
import type { Conversation, PageId } from "../types";
import { useTheme } from "../context/ThemeContext";
import { BrandLogo } from "./BrandLogo";

interface SidebarProps {
  activePage: PageId;
  onSelectPage: (page: PageId) => void;
  onOpenShield: () => void;
  conversations: Conversation[];
  activeConversationId: number | null;
  onSelectConversation: (id: number) => void;
  onNewChat: () => void;
  onRenameConversation: (id: number, title: string) => void;
  onPinConversation: (id: number, isPinned: boolean) => void;
  onDeleteConversation: (id: number) => void;
  searchQuery: string;
  onSearchChange: (q: string) => void;
  collapsed: boolean;
  onToggleCollapse: () => void;
}

const NAV_ITEMS: { id: PageId; label: string; icon: React.ComponentType<{ className?: string }> }[] = [
  { id: "chat", label: "Chat", icon: MessageSquare },
  { id: "memory", label: "Saved Content", icon: BookmarkCheck },
  { id: "intentions", label: "My Goals", icon: Target },
  { id: "graph", label: "Knowledge Graph", icon: GitBranch },
  { id: "dashboard", label: "Insights", icon: Activity },
  { id: "capabilities", label: "Capabilities", icon: Layers },
];

type GroupName = "Pinned" | "Today" | "Yesterday" | "Previous 7 Days" | "Older";

function groupConversations(convs: Conversation[]): { group: GroupName; items: Conversation[] }[] {
  const now = new Date();
  const startToday = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime();
  const startYesterday = startToday - 86400000;
  const startWeek = startToday - 7 * 86400000;

  const buckets: Record<GroupName, Conversation[]> = {
    Pinned: [],
    Today: [],
    Yesterday: [],
    "Previous 7 Days": [],
    Older: [],
  };

  for (const c of convs) {
    if (c.is_pinned) {
      buckets.Pinned.push(c);
      continue;
    }
    const ts = new Date(c.updated_at).getTime();
    if (ts >= startToday) buckets.Today.push(c);
    else if (ts >= startYesterday) buckets.Yesterday.push(c);
    else if (ts >= startWeek) buckets["Previous 7 Days"].push(c);
    else buckets.Older.push(c);
  }

  const order: GroupName[] = ["Pinned", "Today", "Yesterday", "Previous 7 Days", "Older"];
  return order.filter((g) => buckets[g].length > 0).map((g) => ({ group: g, items: buckets[g] }));
}

export function Sidebar({
  activePage,
  onSelectPage,
  onOpenShield,
  conversations,
  activeConversationId,
  onSelectConversation,
  onNewChat,
  onRenameConversation,
  onPinConversation,
  onDeleteConversation,
  searchQuery,
  onSearchChange,
  collapsed,
  onToggleCollapse,
}: SidebarProps) {
  const { theme, toggleTheme } = useTheme();
  const [editingId, setEditingId] = useState<number | null>(null);
  const [editTitle, setEditTitle] = useState("");

  const grouped = useMemo(() => groupConversations(conversations), [conversations]);

  const startRename = (c: Conversation) => {
    setEditingId(c.id);
    setEditTitle(c.title);
  };

  const commitRename = (id: number) => {
    if (editTitle.trim()) {
      onRenameConversation(id, editTitle.trim());
    }
    setEditingId(null);
  };

  return (
    <aside
      data-testid="app-sidebar"
      className={`${
        collapsed ? "w-[68px]" : "w-[258px]"
      } shrink-0 flex flex-col h-full bg-[var(--sidebar-background)] border-r border-[var(--border)] transition-all duration-200 select-none`}
    >
      {/* Top: Brand + Collapse */}
      <div className="px-3.5 pt-3.5 pb-2.5 flex items-center justify-between gap-2">
        <BrandLogo compact={collapsed} size={28} />
        <button
          type="button"
          onClick={onToggleCollapse}
          aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
          className="p-1.5 rounded-lg text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-[var(--surface-hover)] transition-colors"
        >
          {collapsed ? <PanelLeftOpen className="w-[18px] h-[18px]" /> : <PanelLeftClose className="w-[18px] h-[18px]" />}
        </button>
      </div>

      {/* Primary New Chat Action */}
      <div className="px-3 pb-3">
        <button
          type="button"
          data-testid="new-chat-button"
          onClick={() => {
            onNewChat();
            onSelectPage("chat");
          }}
          title="New Chat"
          className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-lg bg-[#6D28D9] hover:bg-[#5B21B6] active:bg-[#4C1D95] dark:bg-[#7C3AED] dark:hover:bg-[#6D28D9] text-white text-[13px] font-medium transition-colors duration-150"
        >
          <Plus className="w-4 h-4 shrink-0" />
          {!collapsed && <span>New Chat</span>}
        </button>
      </div>

      {/* Navigation */}
      <nav aria-label="Main navigation" className="px-2.5 space-y-0.5">
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const active = activePage === item.id;
          return (
            <button
              key={item.id}
              type="button"
              data-testid={`nav-${item.id}`}
              onClick={() => onSelectPage(item.id)}
              title={item.label}
              className={`w-full flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-[14px] transition-colors duration-150 ${
                active
                  ? "bg-[var(--lavender)] text-[#5B21B6] dark:text-[#C4B5FD] font-medium"
                  : "text-[var(--text-secondary)] hover:bg-[var(--surface-hover)] hover:text-[var(--text-primary)]"
              }`}
            >
              <Icon
                className={`w-[18px] h-[18px] shrink-0 ${
                  active ? "text-[#6D28D9] dark:text-[#A78BFA]" : ""
                }`}
              />
              {!collapsed && <span className="truncate">{item.label}</span>}
            </button>
          );
        })}

        <button
          type="button"
          data-testid="nav-shield"
          onClick={onOpenShield}
          title="SIM Shield"
          className="w-full flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-[14px] text-[var(--text-secondary)] hover:bg-[var(--surface-hover)] hover:text-[#6D28D9] dark:hover:text-[#C4B5FD] transition-colors duration-150"
        >
          <Shield className="w-[18px] h-[18px] shrink-0" />
          {!collapsed && <span className="truncate">SIM Shield</span>}
        </button>
      </nav>

      {/* Search & Grouped History */}
      {!collapsed && (
        <div className="mt-4 px-2.5 flex-1 flex flex-col min-h-0">
          <div className="relative mb-2.5">
            <Search className="w-3.5 h-3.5 absolute left-2.5 top-2.5 text-[var(--text-muted)]" />
            <input
              value={searchQuery}
              onChange={(e) => onSearchChange(e.target.value)}
              placeholder="Search chats..."
              aria-label="Search conversations"
              className="w-full pl-8 pr-2.5 py-1.5 text-xs rounded-lg bg-[var(--surface)] border border-[var(--border)] text-[var(--text-primary)] placeholder:text-[var(--text-muted)] focus:outline-none focus:border-[#8B5CF6]"
            />
          </div>

          <div className="flex-1 overflow-y-auto space-y-3 pr-0.5">
            {grouped.length === 0 ? (
              <p className="text-[12px] text-[var(--text-muted)] px-2 py-4">
                No conversations yet.
              </p>
            ) : (
              grouped.map((g) => (
                <div key={g.group}>
                  <div className="px-2 pb-1 text-[11px] font-medium text-[var(--text-muted)]">
                    {g.group}
                  </div>
                  <div className="space-y-0.5">
                    {g.items.map((c) => {
                      const isActive = activePage === "chat" && activeConversationId === c.id;
                      return (
                        <div
                          key={c.id}
                          className={`group flex items-center gap-1 px-2 py-1.5 rounded-lg text-[13px] transition-colors ${
                            isActive
                              ? "bg-[var(--lavender)] text-[#5B21B6] dark:text-[#C4B5FD] font-medium"
                              : "text-[var(--text-secondary)] hover:bg-[var(--surface-hover)] hover:text-[var(--text-primary)]"
                          }`}
                        >
                          {editingId === c.id ? (
                            <div className="flex items-center gap-1 w-full">
                              <input
                                value={editTitle}
                                onChange={(e) => setEditTitle(e.target.value)}
                                onKeyDown={(e) => {
                                  if (e.key === "Enter") commitRename(c.id);
                                  if (e.key === "Escape") setEditingId(null);
                                }}
                                className="flex-1 min-w-0 bg-[var(--surface)] px-1.5 py-0.5 rounded text-xs border border-[#8B5CF6] text-[var(--text-primary)]"
                                autoFocus
                              />
                              <button
                                type="button"
                                onClick={() => commitRename(c.id)}
                                aria-label="Save title"
                                className="text-[#15803D]"
                              >
                                <Check className="w-3.5 h-3.5" />
                              </button>
                              <button
                                type="button"
                                onClick={() => setEditingId(null)}
                                aria-label="Cancel rename"
                                className="text-[var(--text-muted)]"
                              >
                                <X className="w-3.5 h-3.5" />
                              </button>
                            </div>
                          ) : (
                            <>
                              <button
                                type="button"
                                onClick={() => {
                                  onSelectConversation(c.id);
                                  onSelectPage("chat");
                                }}
                                className="flex-1 text-left truncate"
                                title={c.title}
                              >
                                {c.title}
                              </button>
                              <div className="hidden group-hover:flex group-focus-within:flex items-center gap-0.5 shrink-0">
                                <button
                                  type="button"
                                  onClick={() => onPinConversation(c.id, !c.is_pinned)}
                                  aria-label={c.is_pinned ? "Unpin conversation" : "Pin conversation"}
                                  className="p-1 rounded text-[var(--text-muted)] hover:text-[#6D28D9]"
                                >
                                  {c.is_pinned ? <PinOff className="w-3 h-3" /> : <Pin className="w-3 h-3" />}
                                </button>
                                <button
                                  type="button"
                                  onClick={() => startRename(c)}
                                  aria-label="Rename conversation"
                                  className="p-1 rounded text-[var(--text-muted)] hover:text-[#6D28D9]"
                                >
                                  <Pencil className="w-3 h-3" />
                                </button>
                                <button
                                  type="button"
                                  onClick={() => onDeleteConversation(c.id)}
                                  aria-label="Delete conversation"
                                  className="p-1 rounded text-[var(--text-muted)] hover:text-[#C62828]"
                                >
                                  <Trash2 className="w-3 h-3" />
                                </button>
                              </div>
                            </>
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      )}

      {/* Bottom: Settings & Theme Toggle */}
      <div className="mt-auto p-2.5 border-t border-[var(--border)] flex items-center justify-between gap-1">
        <button
          type="button"
          data-testid="nav-settings"
          onClick={() => onSelectPage("settings")}
          title="Settings"
          className={`flex items-center gap-2 px-2.5 py-1.5 rounded-lg text-[13px] transition-colors ${
            activePage === "settings"
              ? "bg-[var(--lavender)] text-[#5B21B6] dark:text-[#C4B5FD] font-medium"
              : "text-[var(--text-secondary)] hover:bg-[var(--surface-hover)] hover:text-[var(--text-primary)]"
          }`}
        >
          <Settings className="w-[17px] h-[17px] shrink-0" />
          {!collapsed && <span>Settings</span>}
        </button>

        <button
          type="button"
          data-testid="theme-toggle-btn"
          onClick={toggleTheme}
          aria-label={theme === "dark" ? "Switch to light theme" : "Switch to dark theme"}
          title={theme === "dark" ? "Light theme" : "Dark theme"}
          className="p-1.5 rounded-lg text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-[var(--surface-hover)] transition-colors"
        >
          {theme === "dark" ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
        </button>
      </div>
    </aside>
  );
}
