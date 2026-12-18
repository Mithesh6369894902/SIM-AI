import { useState } from "react";
import { BookmarkPlus, Check, ExternalLink, Pencil, Search, Trash2, Upload, X } from "lucide-react";
import { api } from "../api/client";
import type { ContentSearchHit, Intention, SavedContent } from "../types";

interface ContentMemoryPageProps {
  contents: SavedContent[];
  intentions: Intention[];
  onRefresh: () => void;
}

export function ContentMemoryPage({ contents, intentions, onRefresh }: ContentMemoryPageProps) {
  const [title, setTitle] = useState("");
  const [text, setText] = useState("");
  const [sourceUrl, setSourceUrl] = useState("");
  const [platform, setPlatform] = useState("X / Twitter");
  const [purpose, setPurpose] = useState("");
  const [intentionId, setIntentionId] = useState<string>("");
  const [saving, setSaving] = useState(false);
  const [deltaBanner, setDeltaBanner] = useState<{
    repeated: string[];
    newConcepts: string[];
    conflicts: string[];
  } | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [searchQuery, setSearchQuery] = useState("");
  const [searchHits, setSearchHits] = useState<ContentSearchHit[] | null>(null);
  const [platformFilter, setPlatformFilter] = useState<string>("all");
  const [editingItem, setEditingItem] = useState<SavedContent | null>(null);
  const [editTitle, setEditTitle] = useState("");
  const [editText, setEditText] = useState("");
  const [editPurpose, setEditPurpose] = useState("");

  const startEdit = (item: SavedContent) => {
    setEditingItem(item);
    setEditTitle(item.title);
    setEditText(item.text);
    setEditPurpose(item.user_purpose || "");
  };

  const commitEdit = async () => {
    if (!editingItem || !editTitle.trim() || !editText.trim()) return;
    await api.updateContent(editingItem.id, {
      title: editTitle.trim(),
      text: editText.trim(),
      source_url: editingItem.source_url || undefined,
      platform: editingItem.platform,
      user_purpose: editPurpose.trim() || undefined,
      intention_id: editingItem.intention_id ?? null,
    });
    setEditingItem(null);
    onRefresh();
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim() || !text.trim()) return;
    setSaving(true);
    setError(null);
    try {
      const res = await api.createContent({
        title: title.trim(),
        text: text.trim(),
        source_url: sourceUrl.trim() || undefined,
        platform,
        user_purpose: purpose.trim() || undefined,
        intention_id: intentionId ? Number(intentionId) : null,
      });
      setDeltaBanner({
        repeated: res.knowledge_delta.repeated_concepts || [],
        newConcepts: res.knowledge_delta.new_concepts || [],
        conflicts: res.knowledge_delta.conflicting_info || [],
      });
      setTitle("");
      setText("");
      setSourceUrl("");
      setPurpose("");
      onRefresh();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setSaving(false);
    }
  };

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setError(null);
    const fd = new FormData();
    fd.append("file", file);
    fd.append("platform", "Uploaded Document");
    if (intentionId) fd.append("intention_id", intentionId);
    try {
      const res = await api.uploadContent(fd);
      setDeltaBanner({
        repeated: res.knowledge_delta.repeated_concepts || [],
        newConcepts: res.knowledge_delta.new_concepts || [],
        conflicts: res.knowledge_delta.conflicting_info || [],
      });
      onRefresh();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery.trim()) {
      setSearchHits(null);
      return;
    }
    try {
      const hits = await api.searchContent(searchQuery.trim(), 8);
      setSearchHits(hits);
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const handleDelete = async (id: number) => {
    await api.deleteContent(id);
    if (searchHits) {
      setSearchHits(searchHits.filter((h) => h.content.id !== id));
    }
    onRefresh();
  };

  return (
    <div className="p-6 max-w-6xl mx-auto space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">Semantic Episodic Memory</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Save social media posts, notes, and documents with purpose and intention links.
          </p>
        </div>
        <label className="cursor-pointer px-3.5 py-2 rounded-xl bg-slate-200 dark:bg-[var(--background-secondary)] hover:bg-slate-300 dark:hover:bg-navy-700 text-xs font-medium flex items-center gap-2">
          <Upload className="w-4 h-4 text-[#6D28D9]" />
          <span>Upload .txt / .md / .pdf</span>
          <input type="file" accept=".txt,.md,.pdf" onChange={handleUpload} className="hidden" />
        </label>
      </div>

      {error && (
        <div className="p-3 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-500 text-xs">
          {error}
        </div>
      )}

      {deltaBanner && (
        <div className="p-4 rounded-2xl bg-teal-500/10 border border-[#8B5CF6]/30 text-xs space-y-1.5">
          <div className="font-semibold text-teal-700 dark:text-teal-300">
            Personal Knowledge Delta Computed
          </div>
          <div>
            <strong>New concepts:</strong> {deltaBanner.newConcepts.join(", ") || "None"}
          </div>
          <div>
            <strong>Repeated concepts:</strong> {deltaBanner.repeated.join(", ") || "None"}
          </div>
          {deltaBanner.conflicts.length > 0 && (
            <div className="text-amber-600 dark:text-amber-300">
              <strong>Potential conflicts:</strong> {deltaBanner.conflicts.join(" | ")}
            </div>
          )}
        </div>
      )}

      {/* Add Content Form */}
      <form
        onSubmit={handleSave}
        className="p-5 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-[var(--surface)] space-y-3 shadow-sm"
      >
        <div className="text-sm font-semibold flex items-center gap-2 text-slate-900 dark:text-white">
          <BookmarkPlus className="w-4 h-4 text-[#6D28D9]" />
          <span>Save Social Media Content</span>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          <input
            required
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Title or topic..."
            className="px-3 py-2 rounded-xl bg-slate-100 dark:bg-[var(--background-secondary)] text-sm focus:outline-none focus:ring-1 focus:ring-teal-500"
          />
          <select
            value={platform}
            onChange={(e) => setPlatform(e.target.value)}
            className="px-3 py-2 rounded-xl bg-slate-100 dark:bg-[var(--background-secondary)] text-sm focus:outline-none"
          >
            <option>X / Twitter</option>
            <option>Reddit</option>
            <option>YouTube</option>
            <option>LinkedIn</option>
            <option>Instagram</option>
            <option>Slack / DM</option>
            <option>Manual</option>
          </select>
          <select
            value={intentionId}
            onChange={(e) => setIntentionId(e.target.value)}
            className="px-3 py-2 rounded-xl bg-slate-100 dark:bg-[var(--background-secondary)] text-sm focus:outline-none"
          >
            <option value="">Link to Intention (optional)</option>
            {intentions.map((i) => (
              <option key={i.id} value={i.id}>
                {i.title}
              </option>
            ))}
          </select>
        </div>

        <textarea
          required
          rows={3}
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Paste the post text, thread excerpt, or tutorial notes..."
          className="w-full px-3 py-2 rounded-xl bg-slate-100 dark:bg-[var(--background-secondary)] text-sm focus:outline-none focus:ring-1 focus:ring-teal-500"
        />

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <input
            value={sourceUrl}
            onChange={(e) => setSourceUrl(e.target.value)}
            placeholder="Original source URL (https://...)"
            className="px-3 py-2 rounded-xl bg-slate-100 dark:bg-[var(--background-secondary)] text-sm focus:outline-none"
          />
          <input
            value={purpose}
            onChange={(e) => setPurpose(e.target.value)}
            placeholder="Why are you saving this? (User-confirmed purpose)"
            className="px-3 py-2 rounded-xl bg-slate-100 dark:bg-[var(--background-secondary)] text-sm focus:outline-none"
          />
        </div>

        <button
          type="submit"
          disabled={saving}
          className="px-4 py-2 rounded-xl bg-[#6D28D9] hover:bg-[#5B21B6] text-white text-sm font-medium transition-colors"
        >
          {saving ? "Indexing..." : "Save & Analyze Delta"}
        </button>
      </form>

      {/* Semantic Search + Platform Filter */}
      <form onSubmit={handleSearch} className="flex flex-wrap gap-2">
        <div className="relative flex-1 min-w-[220px]">
          <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
          <input
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Semantic search by vague clue, concept, or forgotten problem..."
            className="w-full pl-9 pr-3 py-2.5 rounded-xl bg-white dark:bg-[var(--surface)] border border-slate-200 dark:border-slate-800 text-sm focus:outline-none focus:border-[#14B8A6]"
          />
        </div>
        <select
          aria-label="Filter by platform"
          value={platformFilter}
          onChange={(e) => setPlatformFilter(e.target.value)}
          className="px-3 py-2 rounded-xl bg-white dark:bg-[var(--surface)] border border-slate-200 dark:border-slate-800 text-xs"
        >
          <option value="all">All Platforms</option>
          {Array.from(new Set(contents.map((c) => c.platform))).map((p) => (
            <option key={p} value={p}>
              {p}
            </option>
          ))}
        </select>
        <button
          type="submit"
          className="px-4 py-2 rounded-xl bg-[#14B8A6] hover:bg-[#5EEAD4] text-[#070D19] text-sm font-semibold"
        >
          Search
        </button>
        {searchHits && (
          <button
            type="button"
            onClick={() => {
              setSearchQuery("");
              setSearchHits(null);
            }}
            className="px-3 py-2 rounded-xl bg-slate-200 dark:bg-[#152238] text-xs"
          >
            Reset
          </button>
        )}
      </form>

      {/* Results / Saved List */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {(searchHits ? searchHits.map((h) => ({ item: h.content, score: h.score })) : contents.map((c) => ({ item: c, score: null })))
          .filter(({ item }) => platformFilter === "all" || item.platform === platformFilter)
          .map(
          ({ item, score }) => (
            <div
              key={item.id}
              className="p-4 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-[var(--surface)] flex flex-col justify-between gap-3 shadow-sm"
            >
              <div>
                {editingItem?.id === item.id ? (
                  <div className="space-y-2">
                    <input
                      value={editTitle}
                      onChange={(e) => setEditTitle(e.target.value)}
                      className="w-full px-2.5 py-1.5 rounded-lg bg-slate-100 dark:bg-[var(--background)] text-xs font-semibold"
                    />
                    <textarea
                      rows={3}
                      value={editText}
                      onChange={(e) => setEditText(e.target.value)}
                      className="w-full px-2.5 py-1.5 rounded-lg bg-slate-100 dark:bg-[var(--background)] text-xs"
                    />
                    <input
                      value={editPurpose}
                      onChange={(e) => setEditPurpose(e.target.value)}
                      placeholder="Purpose..."
                      className="w-full px-2.5 py-1.5 rounded-lg bg-slate-100 dark:bg-[var(--background)] text-xs"
                    />
                    <div className="flex gap-2 justify-end">
                      <button type="button" onClick={() => setEditingItem(null)} className="px-2.5 py-1 rounded bg-slate-200 dark:bg-[#152238] text-xs inline-flex items-center gap-1">
                        <X className="w-3 h-3" /> Cancel
                      </button>
                      <button type="button" onClick={commitEdit} className="px-2.5 py-1 rounded bg-[#14B8A6] text-[#070D19] text-xs font-semibold inline-flex items-center gap-1">
                        <Check className="w-3 h-3" /> Save
                      </button>
                    </div>
                  </div>
                ) : (
                  <>
                <div className="flex items-start justify-between gap-2">
                  <h3 className="text-sm font-semibold text-slate-900 dark:text-white">
                    {item.title}
                  </h3>
                  <div className="flex items-center gap-1.5 shrink-0">
                    {score !== null && (
                      <span className="px-2 py-0.5 rounded-full text-[11px] bg-teal-500/15 text-[#6D28D9] font-mono">
                        sim {score.toFixed(2)}
                      </span>
                    )}
                    <span className="px-2 py-0.5 rounded-full text-[11px] bg-slate-100 dark:bg-[var(--background-secondary)] text-slate-600 dark:text-slate-300">
                      {item.platform}
                    </span>
                  </div>
                </div>
                <p className="mt-2 text-xs text-slate-600 dark:text-slate-300 line-clamp-4 whitespace-pre-wrap">
                  {item.text}
                </p>
                {item.user_purpose && (
                  <p className="mt-2 text-xs text-[#6D28D9] dark:text-[#A78BFA]">
                    <strong>Purpose:</strong> {item.user_purpose}
                  </p>
                )}
                {item.concepts.length > 0 && (
                  <div className="flex flex-wrap gap-1 mt-2">
                    {item.concepts.slice(0, 6).map((c) => (
                      <span
                        key={c}
                        className="px-1.5 py-0.5 rounded bg-slate-100 dark:bg-[var(--background-secondary)] text-[10px] text-slate-500 dark:text-slate-400"
                      >
                        #{c}
                      </span>
                    ))}
                  </div>
                )}
                  </>
                )}
              </div>

              <div className="flex items-center justify-between pt-2 border-t border-slate-100 dark:border-slate-800 text-xs">
                {item.source_url ? (
                  <a
                    href={item.source_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center gap-1 text-[#6D28D9] dark:text-[#A78BFA] hover:underline truncate max-w-[200px]"
                  >
                    <ExternalLink className="w-3 h-3 shrink-0" />
                    <span className="truncate">{item.source_url}</span>
                  </a>
                ) : (
                  <span className="text-slate-400">Local note</span>
                )}
                <div className="flex items-center gap-3">
                  <button
                    onClick={() => startEdit(item)}
                    className="text-slate-400 hover:text-[#14B8A6] flex items-center gap-1"
                  >
                    <Pencil className="w-3.5 h-3.5" />
                    <span>Edit</span>
                  </button>
                  <button
                    onClick={() => handleDelete(item.id)}
                    className="text-slate-400 hover:text-rose-500 flex items-center gap-1"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                    <span>Delete</span>
                  </button>
                </div>
              </div>
            </div>
          )
        )}
      </div>

      {contents.length === 0 && (
        <div className="text-center py-12 text-sm text-slate-400 border border-dashed border-slate-300 dark:border-slate-800 rounded-2xl">
          No content saved yet. Add a social media post above or load the demo dataset in Settings / Dashboard.
        </div>
      )}
    </div>
  );
}
