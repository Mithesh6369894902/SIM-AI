# SIM AI — Viva Questions & Answers (75+ Questions)

## Section A: Core Concept & Innovation
1. **What is SIM AI?** Social Media Intelligence Mechanisms — a privacy-preserving hybrid LLM chatbot with persistent intention/memory tracking (SIM Intelligence) and an isolated ephemeral safety workspace (SIM Shield).
2. **Why can't someone simply use ChatGPT?** General chatbots don't track persistent Intent DNA, Knowledge Delta, or Information Debt across your saved posts, and pasting blackmail/PII screenshots into cloud chatbots sends sensitive data externally.
3. **Did you train your own LLM?** No. SIM AI orchestrates pre-trained models (`qwen2.5:3b` locally via Ollama and `gemini-3.1-flash-lite` via `google-genai`) combined with deterministic safety, PII, and intention engines.
4. **What is your original contribution?** The dual-mode privacy architecture, Intent DNA / Knowledge Delta / Information Debt / Outcome Closure engines, 4 deterministic safety engines with strict enumerated LLM allowlisting, and offline browser OCR + ephemeral attachment pipeline.
5. **How does your application differ from existing tools?** It unifies productivity/learning continuity with an isolated zero-persistence safety mode that never sends sensitive inputs to cloud LLMs.

## Section B: Generative AI, Transformers & LLMs
6. **What is a Transformer?** A neural network architecture relying on self-attention to model relationships across all tokens in a sequence simultaneously.
7. **What is tokenization?** Splitting text into subword units (tokens) mapped to integer IDs before embedding and attention layers.
8. **What is an LLM?** A large-scale autoregressive Transformer trained on vast text corpora to predict next tokens and follow instructions.
9. **What is `qwen2.5:3b`?** Alibaba's 3.1-billion-parameter Qwen 2.5 instruction-tuned model, quantized (`Q4_K_M`, ~1.93 GB) for CPU-friendly local execution.
10. **What is `gemini-3.1-flash-lite`?** Google's lightweight, low-latency cloud Gemini model accessed via the official `google-genai` SDK.
11. **Why do you need both Gemini and Ollama?** Gemini gives fast (~1.54 s) cloud responses for general consented queries; Ollama guarantees 100% offline/on-device privacy for local chats and SIM Shield.
12. **What is `temperature`?** Controls output randomness (0.1 for deterministic Shield JSON explanations; 0.3 for Standard Mode).
13. **What is `num_ctx`?** Context window token budget (`512` in Shield for speed, `2048` in Standard Mode).
14. **What is `num_predict`?** Maximum generated tokens (`170` in Shield so JSON closes cleanly without truncation).
15. **What happens when the LLM hallucinates?** Deterministic safety levels and approved guidance are never overridden by the LLM; Shield validates LLM JSON via Pydantic + forbidden-pattern regex and falls back deterministically if invalid.
16. **Why use `keep_alive=0` in Shield?** It unloads `qwen2.5:3b` from Ollama memory after Shield inference rather than retaining model state.
17. **What is prompt engineering in SIM AI?** Structuring system prompts with explicit capability context, JSON schema constraints, and strict grounding rules ("never fabricate URLs or intentions").
18. **Why use `LLM_INFERENCE_SEMAPHORE = Semaphore(1)`?** Prevents concurrent local Ollama calls from thrashing the 8 GB RAM / Ryzen 5 5500U CPU.

## Section C: Embeddings, FAISS & RAG
19. **What is an embedding?** A dense numerical vector (`384` dimensions here) representing semantic meaning so similar texts lie close in vector space.
20. **Which embedding model do you use?** `sentence-transformers/all-MiniLM-L6-v2` cached locally (`local_files_only=True`), with a deterministic `hashing-tfidf-384` offline fallback.
21. **What is FAISS?** Meta's Facebook AI Similarity Search library; we use `IndexFlatIP` on L2-normalized vectors for exact cosine similarity search.
22. **What is RAG?** Retrieval-Augmented Generation — fetching relevant stored content first and injecting it into the LLM prompt to ground responses.
23. **How does Semantic Search handle paraphrases?** `all-MiniLM-L6-v2` maps synonymous phrases (e.g., *"lost bookmark"* and *"saved tutorial"*) to nearby vectors even without exact keyword overlap.
24. **Is FAISS used in Shield Mode?** Never. Shield Mode is strictly prohibited from reading or writing FAISS or SQLite.

## Section D: Intelligence Engines
25. **What is Intent DNA?** Structured user-confirmed goals containing requirements, linked content, and completion evidence.
26. **What is Knowledge Delta?** Comparing incoming posts against retrieved history to separate *new*, *repeated*, and *conflicting* concepts.
27. **What is Information Debt?** Tracking unresolved prerequisites, missing tutorial steps, and unanswered questions without inventing facts.
28. **What is Outcome Closure?** Deterministic state machine (`created` -> ... -> `completed_with_user_confirmation` / `completed_with_verified_evidence` / `abandoned`); consuming info never auto-completes a goal.
29. **How are the 15 capabilities routed?** `detect_capability` supports manual user selection or automatic keyword/intent scoring.
30. **What is Knowledge Graph?** A NetworkX-backed graph linking Intentions, Saved Content, Concepts, and Requirements.

## Section E: SIM Shield, Safety & Privacy
31. **How do you prevent private information leakage?** Separate React feature tree, separate `/api/shield/*` router, `Host`/`Origin` + `X-Shield` CSRF checks, `no-store` headers, zero SQLite/FAISS/localStorage writes, and strict allowlist for local LLM.
32. **What are the 4 safety engines?** MindGuard (coercion/guilt), ThreatGuard (blackmail/immediate danger), PrivacyGuard (cumulative exposure), FraudGuard (fake internships/OTP scams).
33. **Are the safety engines trained ML models?** No, they are transparent deterministic contextual/chronological rule engines.
34. **What are the 5 qualitative assessment levels?** `insufficient_context`, `no_clear_indicators_detected`, `potential_concern`, `elevated_concern`, `urgent_safety_concern`.
35. **Why not output danger percentages like "87% dangerous"?** Uncalibrated percentages mislead users; qualitative tiers with explicit uncertainty are safer and more honest.
36. **How does PII masking work?** Local regex rules mask phones, emails, OTPs/credentials, PAN/Aadhaar-like IDs, and locations into placeholders like `[PHONE]`, `[CREDENTIAL]` before analysis.
37. **What is the strict LLM allowlist?** `ShieldAllowlistContext` passes only enumerated categories, indicator IDs, line positions, and language—never raw messages or PII.
38. **How does Emergency Clear & Exit work?** Aborts active `AbortController`s, revokes `blob:` URLs, terminates the OCR Web Worker, wipes React state, and renders a neutral blank screen in `< 100 ms` (`87.1 ms` measured).
39. **Can this system guarantee user safety or forensic RAM erasure?** No. Application-level clearing cannot wipe OS pagefiles, clipboard history, or external devices, and software cannot replace emergency services (`112` / `1930`).
40. **How does Cloud Consent work?** Standard Mode defaults to `SIM Local`; switching to `SIM Cloud` opens a modal disclosing Google Gemini processing and free-tier terms, and sends `cloud_consent=True` only for that active cloud session without auto-sending local saved memory.

## Section F: OCR, Attachments & Full-Stack Engineering
41. **How does screenshot OCR work?** `tesseract.js` runs in a browser Web Worker using locally bundled `/ocr/worker.min.js`, WASM cores, and `eng.traineddata.gz` / `tam.traineddata.gz` with `cacheMethod: "none"`.
42. **How do you handle incorrect OCR recognition?** `ShieldExtractionReview.tsx` always lets the user review and edit extracted text (and warns on low confidence or Tamil script) before safety analysis.
43. **How are WhatsApp exports anonymized?** `whatsappParser.ts` skips system lines, flags omitted media, and replaces sender names with `Participant A`, `Participant B`, etc.
44. **How are PDFs processed safely?** `pypdf` reads from `io.BytesIO` in RAM (max 5 MB, 20 pages, 20k chars), rejects encrypted PDFs, and never executes embedded JS or external links.
45. **How is image metadata handled?** `Pillow` inspects EXIF/PNG chunks in RAM for category warnings (GPS, device, timestamp) and strips metadata only when the user clicks *Download metadata-free copy*.
46. **Why FastAPI?** Async Python, Pydantic v2 validation, automatic OpenAPI docs, and clean SSE streaming.
47. **Why SQLite with WAL mode?** Zero-setup local persistence with `PRAGMA journal_mode=WAL` and indexed queries for fast single-user desktop performance.
48. **Why React + TypeScript + Vite?** Type-safe UI, fast builds, and `React.lazy` code splitting (cut initial JS by 58.7%).
49. **What security headers are enforced?** `Content-Security-Policy` (allowing `wasm-unsafe-eval` & `blob:` workers for local OCR), `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY`, `Permissions-Policy`.
50. **What happens without an internet connection?** `SIM Local` (`qwen2.5:3b`), `all-MiniLM-L6-v2`, `tesseract.js` OCR, and all 4 Shield deterministic engines continue working 100% offline.

## Section G: Testing, Metrics & Hardware (51–75)
51. **What hardware was tested?** HP Laptop 15s-eq2144au, AMD Ryzen 5 5500U, 8 GB RAM (7.33 GB usable), Windows 11, no dedicated GPU.
52. **Why was `Qwen3.8:27b` not used?** Insufficient RAM on the 8 GB system; `qwen2.5:3b` fits reliably in memory.
53. **How do you measure accuracy?** Precision, Recall, F1, and Urgent Recall on synthetic datasets (120-case dev set + 150-case held-out EN/TA/Tanglish set).
54. **What were the held-out 150-case metrics?** Precision `0.9691`, Recall `0.9895`, F1 `0.9792`, Urgent Recall `0.9778`, Urgent FPs `0`.
55. **How many backend tests pass?** All `51` pytest tests (`test_api`, `test_engines`, `test_security`, `test_shield_privacy`, `test_shield_safety`, `test_shield_llm`, `test_shield_attachments`, `test_phase8_reliability`, `test_phase9_security`, `test_hybrid_providers`).
56. **What is the Gemini live latency?** TTFT `1539.4 ms`, total `1541.7 ms` on `gemini-3.1-flash-lite`.
57. **What is the local Ollama Shield explanation latency?** `34.22 s` with `keep_alive=0` due to cold model load on CPU.
58. **Why is deterministic guidance shown immediately in Shield?** So urgent safety help (`112` / `1930`) is never delayed by the ~34s local LLM explanation.
59. **What is the bundle size improvement?** Initial JS dropped from `888.93 kB` to `372.54 kB` via route/OCR code splitting.
60. **How do you test privacy isolation?** Automated canary-string tests verify zero leakage into SQLite, FAISS, logs, `localStorage`/`sessionStorage`, and Gemini payloads.
61. **How is the frontend verified?** Playwright Chromium across `1920x1080`, `1366x768`, `390x844`, and `360x800` with zero console errors or external URLs.
62. **What is the `Start_SIM_AI.cmd` launcher?** Checks venv, `frontend/dist`, Ollama, port `8000` deduplication, and starts loopback-only `uvicorn`.
63. **What is `Stop_SIM_AI.cmd`?** Cleanly terminates only the process listening on `127.0.0.1:8000`.
64. **What is the `Setup_SIM_AI.cmd` script?** Automates venv creation, pip install, `.env` template copy, and `npm run build`.
65. **How are API keys protected?** Stored only in `backend/.env` (`SecretStr`), excluded by `.gitignore`, never sent to React, and redacted in error messages.
66. **What happens if Gemini times out or hits a rate limit?** `GeminiProvider` raises a sanitized `ProviderError` (`fallback_available=True`), and the UI offers *Retry with SIM Local*.
67. **How is SSE streaming implemented?** FastAPI `StreamingResponse` (`text/event-stream`) emitting `stage`, `meta`, `token`, `error`, and `done` events.
68. **How is `AbortController` used?** Cancels in-flight `fetch` streams, attachment extractions, and Shield analyses immediately on user click or mode switch.
69. **What happens on `pagehide` or 120s expiry in Shield?** All Shield state, timers, object URLs, and OCR workers are wiped automatically.
70. **Why use `cacheMethod: "none"` in `tesseract.js`?** Prevents Tesseract from caching language models or artifacts in browser IndexedDB during private sessions.
71. **What is the Tamil OCR limitation?** Dark-mode Tamil script yielded `53%` confidence in synthetic tests; users are warned and must review/edit text manually.
72. **What is the remaining pytest warning?** A `DeprecationWarning` inside external `starlette/testclient.py:40` (`anyio.abc.BlockingPortal`).
73. **Can Shield ever access Gemini?** No — blocked both in the React UI and by server-side `403` enforcement in `provider_router.py` and `shield.py`.
74. **How is SQLite protected against slow queries?** `PRAGMA journal_mode=WAL` and 4 indexed columns (`conversations`, `messages`, `saved_contents`, `intentions`).
75. **Is SIM AI certified for production?** No — it is a verified academic/internship demonstration prototype with documented limitations.
