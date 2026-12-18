# Changelog

All notable implemented milestones in **SIM AI** (*Social Media Intelligence Mechanisms*), derived from local Git history.

## Unreleased (Local Preparation)
- **Dynamic User-Driven Goals**: Removed all predefined/demo goals and the composer `"Link goal"` dropdown; added neutral `general_chat` routing and simplified `My Goals`.
- **Vercel Deployment Support**: Added `vercel.json`, `.vercelignore`, `VITE_API_BASE_URL` configuration (`frontend/src/config/env.ts`), optional Shield host/origin env extensions, and `VERCEL_DEPLOYMENT.md`.
- **GitHub Publication Preparation**: Redesigned `README.md`, created custom SVG branding (`docs/assets/github-banner.svg`, `docs/assets/sim-logo.svg`, `docs/assets/github-social-preview.png`), consolidated documentation, and added community templates.

## `feat/sim-purple-premium-ui`
- **Royal Purple & Pearl White UI Redesign**: Redesigned the conversational workspace, navigation shell, light/dark themes, and brand identity (`BrandLogo.tsx`, `AssistantAvatar.tsx`, `ShieldEmblem.tsx`).
- **Screenshot Consolidation**: Consolidated verified application screenshots into `docs/screenshots/final/`.

## `v1.0.0-internship` (Tag on `feat/sim-ai-shield`)
- **Phase 10**: Final internship release packaging, Windows startup/stop scripts (`Setup_SIM_AI.cmd`, `Start_SIM_AI.cmd`, `Stop_SIM_AI.cmd`), and verification reports.
- **Phase 9B**: Hybrid LLM routing supporting local Ollama (`qwen2.5:3b`) and consent-gated Google Gemini (`gemini-3.1-flash-lite`) with strict Shield cloud isolation.
- **Phase 9**: Defensive security audit, CSP headers, and semantic paraphrase verification.
- **Phase 8**: Reliability improvements, single-slot LLM scheduler, SQLite indexing, and frontend code splitting.
- **Phase 7**: Private SIM Shield attachment intelligence with offline `tesseract.js` OCR (English & Tamil), in-memory PDF extraction, and WhatsApp export parsing.
- **Phase 6**: Conversational UX enhancements (pinning, editing, markdown, code copy).
- **Phase 5**: Privacy-preserving local LLM Shield explanations via strict indicator allowlist and urgent-concern recall improvements.
- **Phase 4**: Contextual safety engines (**MindGuard**, **ThreatGuard**, **PrivacyGuard**, **FraudGuard**) with chronological escalation reasoning.
- **Phase 3**: Isolated Shield backend, CSRF tokens, Host/Origin validation, and deterministic PII masking.
- **Phase 2**: SIM AI rebranding and isolated Shield React workspace.
- **Baseline**: Core conversational engine, 15 social media intelligence capabilities, FAISS + MiniLM semantic retrieval, NetworkX Knowledge Graph, Intent DNA, Knowledge Delta, Information Debt, and Outcome Closure.
