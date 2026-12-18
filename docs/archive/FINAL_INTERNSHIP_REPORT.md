# SIM AI: A Privacy-Preserving Hybrid Large Language Model Framework for Social Media Intelligence, Contextual Threat Detection and Digital Safety

**Product Tagline:** Speak Freely. Stay Protected.  
**Full Form:** Social Media Intelligence Mechanisms  
**Version:** `v1.0.0-internship`

---

## CHAPTER 1 — INTRODUCTION
### 1.1 Social Media Intelligence & Generative AI
Everyday social media users accumulate hundreds of fragmented posts, tutorials, bookmarks, and messages across platforms. While Large Language Models (LLMs) excel at synthesizing text, conventional chatbots treat every query as an isolated prompt without tracking long-term user intentions, detecting repeated or conflicting advice, or protecting sensitive personal disclosures.

### 1.2 Motivation & Problem Statement
Users face two distinct challenges on social media:
1. **Cognitive & Learning Fragmentation**: Forgotten saved posts, incomplete tutorials, contradictory recommendations, and unfulfilled goals.
2. **Digital Safety & Privacy Threats**: Psychological manipulation, digital blackmail, cumulative privacy exposure across posts, and fake internship/OTP scams—where pasting sensitive screenshots or chats into cloud chatbots risks permanent data exposure.

### 1.3 Objectives, Scope & Target Users
SIM AI solves both problems through a dual-mode, privacy-preserving hybrid LLM architecture for students, early-career professionals, and everyday social media users. It does **not** scrape private accounts or train a new foundation model.

---

## CHAPTER 2 — LITERATURE AND EXISTING SYSTEMS
- **Conventional Conversational AI**: Cloud-first assistants provide strong reasoning but persist conversation logs externally and lack structured intention-closure tracking or deterministic safety boundaries.
- **Cyberbullying & Manipulation Detection**: Academic classifiers often focus on single-message toxicity rather than chronological escalation (e.g., refusal followed by guilt or threats).
- **Privacy-Preserving AI**: Local-only inference (e.g., Ollama) eliminates external transmission for sensitive inputs, while hybrid routing balances cloud speed with local privacy.
- **Research Gap**: Existing tools rarely combine persistent semantic memory + intention tracking in a standard workspace with an isolated, ephemeral, deterministic-first safety workspace. *(Note: Specific external academic citations, DOIs, and publication years should be independently verified by the author before formal bibliography submission.)*

---

## CHAPTER 3 — PROPOSED SYSTEM
SIM AI separates operation into two isolated modes:
- **Mode A — SIM Intelligence**: Persistent SQLite + FAISS semantic memory, 15 social media problem-solving capabilities, Intent DNA, Knowledge Delta, Information Debt, Outcome Closure, Knowledge Graph, Dashboard, and user-consented Hybrid AI (`SIM Local` via Ollama `qwen2.5:3b` or `SIM Cloud` via Google Gemini `gemini-3.1-flash-lite`).
- **Mode B — SIM Shield**: Ephemeral, local-only safety workspace featuring four deterministic contextual safety engines (**MindGuard**, **ThreatGuard**, **PrivacyGuard**, **FraudGuard**), offline browser OCR (`tesseract.js`), WhatsApp/PDF/image metadata inspection, 120-second auto-expiry, and immediate **Clear & Exit**.

---

## CHAPTER 4 — SYSTEM REQUIREMENTS
### 4.1 Tested Hardware Environment
- **Device**: HP Laptop 15s-eq2144au
- **Processor**: AMD Ryzen 5 5500U (6 cores / 12 threads)
- **Memory**: 8 GB DDR4-3200 RAM (7.33 GB Windows-visible RAM)
- **Graphics**: Integrated AMD Radeon Graphics (CPU-only LLM inference)
- **OS**: Windows 11

### 4.2 Software Environment
- Python `3.11.2`, FastAPI `0.115.6`, SQLAlchemy `2.0.36`, SQLite (WAL mode), Pydantic, `google-genai 3.11.1`, `httpx 0.28.1`, `faiss-cpu 1.9.0.post1`, `sentence-transformers 3.3.1`, `pypdf 5.1.0`, `pillow 13.0.0`.
- Node.js `v24.18.0`, npm `11.16.0`, React, TypeScript, Vite, Tailwind CSS, Recharts, `tesseract.js 7.0.0`.
- Ollama `0.40.23` (`qwen2.5:3b`).

---

## CHAPTER 5 — SYSTEM DESIGN
- **Loopback Binding & Security**: FastAPI binds strictly to `127.0.0.1:8000` and serves the built React SPA (`frontend/dist`) with `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY`, and `Permissions-Policy`.
- **Shield Isolation**: `/api/shield/*` enforces `Host`/`Origin` allowlists, `X-Shield` CSRF tokens, `Cache-Control: no-store`, zero SQLite/FAISS imports, and `403` rejection of any `provider=cloud` request.
- **Diagrams**: See `docs/diagrams/01_system_architecture.mmd` through `14_provider_routing.mmd`.

---

## CHAPTER 6 — AI METHODOLOGY
> **Important Distinction**: SIM AI does **not** train a new foundation model. All safety classifications, PII masking, Knowledge Delta, Information Debt, and Outcome Closure transitions are **deterministic rule/heuristic engines** paired with pre-trained local/cloud LLMs (`qwen2.5:3b`, `gemini-3.1-flash-lite`), `all-MiniLM-L6-v2` (384-dim embeddings + FAISS `IndexFlatIP`), and `tesseract.js` LSTM OCR.

---

## CHAPTER 7 — IMPLEMENTATION
### Representative Source Excerpt — Server-Side Provider Authorization (`backend/app/providers/provider_router.py`)
```python
def authorize_and_select_provider(
    requested_provider: str | None,
    *,
    context_mode: str = "intelligence",
    cloud_consent: bool = False,
    ollama_base_url: str | None = None,
    ollama_model: str | None = None,
) -> BaseLLMProvider:
    req = (requested_provider or "local").strip().lower()
    if context_mode == "shield":
        if req != "local" or provider_settings.shield_cloud_enabled:
            raise HTTPException(
                status_code=403,
                detail="SIM Shield is strictly local-only. Cloud providers are never permitted for Shield.",
            )
        return OllamaProvider(base_url=ollama_base_url, default_model=ollama_model)
```

---

## CHAPTER 8 — TESTING AND EVALUATION
- **Backend Automated Suite**: `51 passed, 1 warning (external starlette) in 35.07s`.
- **Synthetic Safety Classification**:
  - **120-case development dataset**: Precision `1.0`, Recall `1.0`, F1 `1.0`, Urgent Recall `1.0`, FPR `0.0`.
  - **150-case held-out multilingual synthetic dataset (50 EN / 50 TA / 50 Tanglish)**: Precision `0.9691`, Recall `0.9895`, F1 `0.9792`, Urgent Recall `0.9778`, Urgent FPs `0`.
- **Live Hybrid Inference**:
  - **Google Gemini (`gemini-3.1-flash-lite`)**: TTFT `1539.4 ms`, Total `1541.7 ms`.
  - **Local Ollama (`qwen2.5:3b`, `keep_alive=0` in Shield)**: `34221.5 ms` (`2.54 tok/s` including cold model load).
- **OCR**: English light (`CER 0.037`), Tanglish dark (`CER 0.0`), mixed `eng+tam` dark (`1598.8 ms`, Tamil script `OCR 53%` — requires manual review).
- **Frontend Bundle**: Initial JS reduced by **58.7%** (`888.93 kB` -> `372.54 kB` after Phase 9B).

---

## CHAPTER 9 — RESULTS AND DISCUSSION
All 20 end-to-end workflows passed synthetic verification (`docs/RELEASE_READINESS.md`), with screenshots captured in `docs/screenshots/final/`. Known gaps include CPU-only `qwen2.5:3b` cold-load latency on 8 GB RAM and dark-mode Tamil script OCR accuracy.

---

## CHAPTER 10 — CONCLUSION AND FUTURE ENHANCEMENTS
SIM AI demonstrates that practical social media intelligence and high-privacy safety assistance can coexist in a single local-first desktop/web application. Future work includes real-world human-annotated evaluation, improved Tamil OCR training/preprocessing, and optional GPU/NPU acceleration.

### Appendices
- **Appendix A**: `docs/API_REFERENCE.md`
- **Appendix B**: `docs/USER_MANUAL.md`
- **Appendix C**: `docs/VIVA_QUESTIONS_AND_ANSWERS.md`
