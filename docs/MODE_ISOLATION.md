# SIM AI — Mode Isolation Architecture

**Modes:**
1. **Mode A — SIM Intelligence**: Personal intelligence, persistent SQLite memory, FAISS semantic retrieval, Knowledge Graph, Intention Tracker, and all 15 capabilities.
2. **Mode B — SIM Shield**: Temporary private safety workspace with isolated React tree (`frontend/src/features/shield/`), isolated ephemeral state (`useShieldEphemeralState`), and zero access to standard conversation history, saved memory, or dashboard analytics.

## Isolation Guarantees (Phase 2)
- **Component Tree Separation**: When `mode === "shield"`, `Sidebar` (and all standard pages) are unmounted. Only `ShieldWorkspace` renders.
- **Zero Standard API Coupling**: `frontend/src/features/shield/` never imports `src/api/client.ts` or calls `/api/chat`, `/api/content`, `/api/conversations`, or `/api/dashboard`.
- **Zero Browser Storage**: `shieldState.ts` never reads or writes `localStorage`, `sessionStorage`, or URL query parameters.
- **Lifecycle Cleanup**: `clearAll()` runs on `Clear & Exit`, mode switch, component unmount, and browser `pagehide`. Pending async requests are aborted via `AbortController` and guarded by a `generationRef` counter.
- **Pre-Phase-3 Safety Guard**: `backendAvailable` is `false`; Shield submission is explicitly disabled until the dedicated `/api/shield/*` backend is built in Phase 3.
