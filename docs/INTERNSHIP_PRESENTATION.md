# SIM AI — Internship Presentation (18 Slides)
*Estimated duration: 10–12 minutes*

## Slide 1: Project Title
- **SIM AI**: *Social Media Intelligence Mechanisms* — "Speak Freely. Stay Protected."
- *Speaker Notes*: Introduce the dual goal of turning fragmented social media into outcomes while protecting user privacy.

## Slide 2: Introduction
- Social media holds valuable tutorials and opportunities alongside manipulative DMs and scams.
- *Diagram*: `01_system_architecture.mmd`

## Slide 3: Problem Statement
- Fragmented bookmarks/unfinished goals + unsafe cloud exposure when seeking help on sensitive chats.

## Slide 4: Motivation
- Users need an assistant that remembers learning goals **when asked**, yet forgets sensitive crises **by design**.

## Slide 5: Existing Systems
- Conventional chatbots (stateless, cloud-logged), basic keyword filters, and standalone OCR tools.

## Slide 6: Research Gap
- No unified framework combining Intent DNA + Knowledge Delta with an isolated, ephemeral, deterministic-first safety workspace.

## Slide 7: Proposed Solution
- Dual-mode SIM AI: **SIM Intelligence** (persistent) + **SIM Shield** (ephemeral, local-only).

## Slide 8: System Architecture
- React + TypeScript SPA, FastAPI loopback backend, SQLite + FAISS, Ollama + consented Gemini.
- *Diagram*: `01_system_architecture.mmd` | *Screenshot*: `docs/screenshots/final/01_homepage.png`

## Slide 9: Technology Stack
- FastAPI, SQLAlchemy, SQLite WAL, `google-genai`, Ollama (`qwen2.5:3b`), `all-MiniLM-L6-v2`, FAISS, NetworkX, React, Tailwind, `tesseract.js`.

## Slide 10: SIM Intelligence (Mode A)
- 15 capabilities, Intent DNA, Knowledge Delta, Information Debt, Outcome Closure, Knowledge Graph, Dashboard.
- *Screenshots*: `docs/screenshots/final/18_content_memory.png`, `docs/screenshots/final/21_dashboard.png`, `docs/screenshots/final/22_knowledge_graph.png`

## Slide 11: SIM Shield (Mode B)
- Zero SQLite/FAISS/cloud writes, `X-Shield` CSRF, 120s auto-expiry, immediate `Clear & Exit`.
- *Diagram*: `04_shield_privacy_architecture.mmd` | *Screenshot*: `docs/screenshots/final/08_shield_welcome.png`

## Slide 12: Four Safety Engines
- **MindGuard**, **ThreatGuard**, **PrivacyGuard**, **FraudGuard** + chronological escalation.
- *Diagram*: `12_safety_assessment_workflow.mmd` | *Screenshots*: `docs/screenshots/final/10_psychological_analysis.png`, `docs/screenshots/final/11_blackmail_detection.png`

## Slide 13: Hybrid LLM Architecture
- `SIM Local` (`qwen2.5:3b`) vs `SIM Cloud` (`gemini-3.1-flash-lite`) with explicit consent modal and local fallback.
- *Diagram*: `02_hybrid_llm_architecture.mmd` | *Screenshots*: `docs/screenshots/final/03_cloud_chat.png`, `docs/screenshots/final/06_model_selector.png`

## Slide 14: Privacy & Security
- Strict enumerated LLM allowlist, CSP headers, loopback binding, canary-verified isolation.

## Slide 15: OCR & Document Analysis
- Offline `tesseract.js` Web Worker (`eng` + `tam`), WhatsApp speaker anonymization, in-memory PDF & EXIF inspection.
- *Diagram*: `11_ocr_workflow.mmd` | *Screenshots*: `docs/screenshots/final/15_ocr_review.png`, `docs/screenshots/final/17_whatsapp_analysis.png`, `docs/screenshots/final/16_pdf_analysis.png`

## Slide 16: Results & Evaluation
- 51/51 backend tests pass; 150-case held-out synthetic F1 `0.9792` (Urgent Recall `0.9778`, 0 Urgent FPs); Gemini TTFT `1.54 s`; Emergency Clear `87.1 ms`.

## Slide 17: Limitations & Future Scope
- 8 GB RAM CPU-only `qwen2.5:3b` cold-load latency (~34s), dark-mode Tamil OCR limitations, future real-world dataset evaluation.

## Slide 18: Conclusion & Questions
- Privacy-preserving hybrid intelligence without sacrificing user trust. Open for Q&A.
