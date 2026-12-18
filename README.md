<p align="center">
  <img src="docs/assets/github-banner.svg" alt="SIM AI — Social Media Intelligence Mechanisms" width="100%" />
</p>

<h1 align="center">SIM AI — Social Media Intelligence Mechanisms</h1>

<p align="center">
  <strong>Speak Freely. Stay Protected.</strong><br/>
  <sub>Understand More. Share Wisely. Stay in Control.</sub>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-6D28D9?style=flat-square&logo=python&logoColor=white" alt="Python 3.11" />
  <img src="https://img.shields.io/badge/FastAPI-0.115.6-5B21B6?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/React-18.3.1-6D28D9?style=flat-square&logo=react&logoColor=white" alt="React" />
  <img src="https://img.shields.io/badge/TypeScript-5.7.2-5B21B6?style=flat-square&logo=typescript&logoColor=white" alt="TypeScript" />
  <img src="https://img.shields.io/badge/Ollama-qwen2.5%3A3b-4C1D95?style=flat-square" alt="Ollama" />
  <img src="https://img.shields.io/badge/Gemini-3.1%20Flash--Lite-6D28D9?style=flat-square" alt="Google Gemini" />
  <img src="https://img.shields.io/badge/FAISS-1.9.0-5B21B6?style=flat-square" alt="FAISS" />
  <img src="https://img.shields.io/badge/SQLite-SQLAlchemy%202.0-4C1D95?style=flat-square&logo=sqlite&logoColor=white" alt="SQLite" />
</p>

<p align="center">
  <a href="#project-overview">Overview</a> ·
  <a href="#key-features">Features</a> ·
  <a href="#application-screenshots">Screenshots</a> ·
  <a href="#system-architecture">Architecture</a> ·
  <a href="#installation-and-configuration">Installation</a> ·
  <a href="#privacy-and-security">Privacy</a> ·
  <a href="#testing-and-evaluation">Evaluation</a> ·
  <a href="#documentation">Documentation</a>
</p>

---

## Project Overview

Social media users save valuable information, exchange personal messages, and consume enormous amounts of content every day. Yet useful information is frequently forgotten, conflicting advice creates confusion, and harmful interactions can develop gradually without being recognised.

**SIM AI** (*Social Media Intelligence Mechanisms*) is a privacy-conscious conversational intelligence platform designed to help users understand social media content, retrieve meaningful information, organise personal knowledge, and recognise potential digital threats.

Through contextual language processing, semantic retrieval, user-controlled memory, and isolated local safety analysis, SIM AI brings everyday social media assistance and digital protection into a unified conversational experience.

---

## Homepage Screenshot

<p align="center">
  <img src="docs/screenshots/final/01_homepage.png" alt="SIM AI Royal Purple and Pearl White Homepage" width="90%" />
</p>

---

## Problem Statement

Everyday social media usage leaves users navigating fragmented information and unmoderated interactions:

- **Forgotten saved content & lost context**: Bookmarks, posts, and notes accumulate without searchable meaning.
- **Repeated information & searching**: Users re-read or re-search concepts they already encountered.
- **Contradictory advice & incomplete tutorials**: Conflicting recommendations and missing prerequisites stall progress.
- **Information overload & unnecessary scrolling**: High-volume feeds obscure actionable takeaways.
- **Forgotten intentions & unfinished learning**: Goals discussed weeks earlier lose continuity without user-controlled tracking.
- **Misunderstood conversations**: Ambiguous tone, sarcasm, or mixed-language messages create confusion.
- **Gradual psychological manipulation, blackmail, privacy exposure & fraud**: Emotional coercion, extortion demands, cumulative personal-data leaks, and social-engineering scams often escalate across multiple messages rather than a single obvious line.

> **Scope Note**: SIM AI analyses only content, messages, screenshots, or documents explicitly provided or saved by the user. It does **not** automatically monitor or scrape third-party social media accounts.

---

## Proposed Solution

SIM AI addresses these challenges by separating **long-term personal knowledge assistance** from **ephemeral digital safety inspection** inside one application:

1. **SIM Intelligence** handles everyday conversations, semantic retrieval over user-saved content, dynamic user-defined goals, Knowledge Delta / Information Debt analysis, and hybrid local/cloud LLM reasoning.
2. **SIM Shield** operates as an isolated, temporary workspace for sensitive messages, screenshots, PDFs, and WhatsApp exports—performing deterministic PII masking, multi-engine contextual threat detection, and optional local-only LLM explanations without saving anything to standard memory or sending data to cloud APIs.

---

## SIM Intelligence

**SIM Intelligence** is the primary conversational workspace:

- **Neutral Conversation & Dynamic Goals**: Ordinary messages route to `general_chat` without forcing goal selection. Persistent goals are created only when the user explicitly requests or confirms them on **My Goals**, and unrelated goals are never injected into off-topic chats.
- **15 Optional Intelligence Capabilities**: Forgotten saved content recovery, lost content retrieval, repeated information detection, incomplete tutorial analysis, unanswered comment assistance, unnecessary scrolling analysis, misunderstood message clarification, contradictory advice reasoning, forgotten intention recovery, information overload reduction, repeated searching prevention, unfinished learning reconstruction, shared content organization, meaningless engagement analysis, and unfulfilled intention tracking.
- **Knowledge Delta & Information Debt**: Compares new inputs against retrieved historical content to highlight repeated vs. new concepts, conflicts, and unresolved steps.
- **Knowledge Graph & Insights**: Visualises relationships across saved content, concepts, and user-defined goals using NetworkX.
- **Hybrid Local + Consent-Based Cloud AI**: Runs offline with Ollama (`qwen2.5:3b`) by default, with optional Google Gemini (`gemini-3.1-flash-lite`) gated behind server configuration and explicit per-session user consent.

---

## SIM Shield

**SIM Shield** is an independently isolated React component tree and FastAPI router designed for sensitive message and attachment inspection:

- **Ephemeral Processing**: Inputs, OCR transcripts, and assessment results stay in temporary memory and auto-expire after **120 seconds**, with an immediate **Clear & Exit** action.
- **Local-Only Enforcement**: Cloud inference is strictly blocked on all `/api/shield/*` endpoints (`SHIELD_CLOUD_ENABLED=false`).
- **Offline Attachment & OCR Intelligence**: Supports PNG/JPG/JPEG screenshots (via locally bundled `tesseract.js` WebAssembly for English and Tamil), text-based PDFs (`pypdf` in RAM), and WhatsApp `.txt` exports.
- **PII Masking**: Replaces detected names, phone numbers, emails, credentials, addresses, and financial identifiers with typed placeholders before summarisation.

| Feature | SIM Intelligence | SIM Shield |
| :--- | :--- | :--- |
| **Primary Purpose** | Knowledge retrieval, learning continuity & goal tracking | Threat, manipulation, privacy & fraud inspection |
| **Storage** | Persistent local SQLite + FAISS index | Ephemeral memory only (no DB, no FAISS, no logs) |
| **Cloud AI (Gemini)** | Optional, requires explicit user consent | **Prohibited** (fail-closed server enforcement) |
| **Local AI (Ollama)** | Default conversational provider (`qwen2.5:3b`) | Optional explanation via strict indicator allowlist |
| **Attachments** | Saved locally to Content Memory | Processed in RAM; metadata inspection & EXIF strip |
| **Result Lifecycle** | Retained until deleted by user | Auto-expires in 120s + manual Clear & Exit |

---

## Four Safety Engines

SIM Shield evaluates submitted text chronologically using four deterministic engines before any optional local LLM explanation runs. *These engines provide heuristic safety indicators for user awareness and are not a clinical, legal, or independently certified security authority.*

<details>
<summary><strong>1. SIM MindGuard</strong> — Emotional coercion, boundary pressure & isolation indicators</summary>

- **Problem Addressed**: Gradual psychological pressure, guilt-tripping, secrecy demands, and repeated boundary violations across messages.
- **How It Works**: Evaluates multi-message chronology, explicit user refusals followed by repeated pressure, and isolation/secrecy patterns rather than flagging a single isolated phrase.
- **Synthetic Example**: *"If you really cared you wouldn't tell your friends; stop ignoring me and send it tonight."*
- **Output Type**: Pattern indicators, severity tier, chronological evidence indices, and supportive non-diagnostic guidance.
- **Limitations**: Sarcasm, inside jokes, or quoted movie lines can occasionally trigger low-severity matches when surrounding context is missing.

</details>

<details>
<summary><strong>2. SIM ThreatGuard</strong> — Threats, digital blackmail & extortion indicators</summary>

- **Problem Addressed**: Explicit threats, exposure/reputation blackmail, sextortion framing, and immediate physical safety risks.
- **How It Works**: Classifies threat framing (direct, quoted, hypothetical, historical, third-party) and escalates exposure + demand combinations to urgent guidance.
- **Synthetic Example**: *"Send ₹5,000 by tonight or I will share your private screenshots with your college group."*
- **Output Type**: Authoritative concern level (`urgent_safety_concern` when warranted) and immediate protective guidance that cannot be suppressed by LLM output.
- **Limitations**: Subtle coded threats without explicit demand or harm terminology may require user-supplied context.

</details>

<details>
<summary><strong>3. SIM PrivacyGuard</strong> — Cumulative personal data exposure</summary>

- **Problem Addressed**: Piecemeal sharing of phone numbers, addresses, institutions, schedules, credentials, or financial details across a thread.
- **How It Works**: Tracks PII categories across message positions using Phase 3 masking outputs and flags high-risk combinations (e.g., location + schedule + identifier).
- **Synthetic Example**: Sharing a hostel address in message 1, daily commute time in message 3, and phone number in message 5.
- **Output Type**: Exposure category summary and minimisation recommendations without persisting original values.
- **Limitations**: Relies on deterministic pattern matching; unstructured colloquial references to locations may not be masked.

</details>

<details>
<summary><strong>4. SIM FraudGuard</strong> — Social engineering, OTP & fake opportunity scams</summary>

- **Problem Addressed**: Fake internship/job fees, impersonation, urgency-driven payment links, and OTP/credential harvesting.
- **How It Works**: Combines financial-request, urgency, credential-solicitation, and suspicious-offer rules across English, Tamil, and Tanglish inputs.
- **Synthetic Example**: *"Congratulations! Pay ₹1,500 registration fee and share the OTP to confirm your remote internship offer."*
- **Output Type**: Fraud category indicators, verification steps, and caution guidance.
- **Limitations**: Novel scam scripts without recognisable payment, credential, or urgency markers may receive lower confidence.

</details>

---

## Key Features

- **Real-Time Streaming Chat**: Server-Sent Events (SSE) with stop generation, regenerate, message editing, Markdown rendering, and syntax-highlighted code blocks with copy buttons.
- **Conversation Management**: Create, search, rename, pin, and delete conversations stored locally in SQLite.
- **Semantic Memory & RAG**: `all-MiniLM-L6-v2` embeddings with FAISS similarity search (with automatic local hashing-TFIDF fallback when offline).
- **Dynamic User-Defined Goals (`My Goals`)**: Unrestricted natural-language goal creation, optional steps/constraints, and explicit user outcome confirmation.
- **Offline Screenshot OCR & Document Parsing**: Client-side `tesseract.js` OCR (English & Tamil), in-memory PDF text extraction, image EXIF inspection/stripping, and WhatsApp chat parsing.
- **Accessible Light & Dark Themes**: Royal Purple & Pearl White default light theme paired with a high-contrast dark theme.

---

## Application Screenshots

| Standard Chat (`SIM Intelligence`) | Hybrid Model Selector |
| :---: | :---: |
| ![Standard Chat](docs/screenshots/final/02_standard_chat.png) | ![Model Selector](docs/screenshots/final/06_model_selector.png) |

| SIM Shield Safety Assessment | MindGuard & ThreatGuard Analysis |
| :---: | :---: |
| ![Shield Assessment](docs/screenshots/final/09_shield_assessment.png) | ![Blackmail Detection](docs/screenshots/final/11_blackmail_detection.png) |

| Editable Offline OCR Review | Saved Content & Semantic Search |
| :---: | :---: |
| ![OCR Review](docs/screenshots/final/15_ocr_review.png) | ![Content Memory](docs/screenshots/final/18_content_memory.png) |

| User-Defined Goals (`My Goals`) | Knowledge Graph |
| :---: | :---: |
| ![My Goals](docs/screenshots/final/20_intention_tracker.png) | ![Knowledge Graph](docs/screenshots/final/22_knowledge_graph.png) |

See [docs/SCREENSHOTS.md](docs/SCREENSHOTS.md) for all 28 screenshots including Dark Theme, Mobile Views, Cloud Consent, PDF Analysis, and WhatsApp Parsing.

---

## System Architecture

```mermaid
flowchart TB
    User["User (Browser / Mobile)"] --> Frontend["React + TypeScript + Vite UI"]
    Frontend -->|"Offline OCR (WASM)"| OCR["Tesseract.js (ENG / TAM)"]
    Frontend -->|"/api/* (Standard)"| Router["FastAPI Backend"]
    Frontend -->|"/api/shield/* (CSRF + Origin)"| ShieldRouter["SIM Shield Router"]

    subgraph Intelligence["SIM Intelligence (Persistent Local Memory)"]
        Router --> Orchestrator["Orchestrator & Capability Router"]
        Orchestrator --> Retrieval["FAISS + MiniLM Semantic Retrieval"]
        Orchestrator --> DB["SQLite (SQLAlchemy)"]
        Orchestrator -->|"Default"| Ollama["Local Ollama (qwen2.5:3b)"]
        Orchestrator -->|"Consented Cloud Only"| Gemini["Google Gemini API"]
    end

    subgraph Shield["SIM Shield (Ephemeral & Local-Only)"]
        ShieldRouter --> Masking["PII Masking & RAM Attachments"]
        Masking --> Engines["MindGuard · ThreatGuard · PrivacyGuard · FraudGuard"]
        Engines -->|"Minimised Allowlist Only"| Ollama
        Engines --> Validation["Deterministic Safety Authority"]
    end

    style Intelligence fill:#F5F3FF,stroke:#6D28D9,color:#1C1925
    style Shield fill:#EDE9FE,stroke:#4C1D95,color:#1C1925
```

Full architectural specifications and 14 Mermaid diagrams are available in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [`docs/diagrams/`](docs/diagrams/).

---

## AI and Retrieval Workflow

SIM AI deliberately separates **probabilistic LLM inference**, **dense vector embeddings**, and **deterministic backend logic**:

- **LLM Inference (Ollama `qwen2.5:3b` / Gemini `gemini-3.1-flash-lite`)**: Generates natural-language responses in Standard Mode and concise, structured JSON explanations in Shield Mode. No custom foundation model training is performed.
- **Embedding & Vector Search (`all-MiniLM-L6-v2` + FAISS)**: Encodes user-saved content into dense vectors for paraphrase-capable retrieval (falling back to deterministic hashing-TFIDF if the transformer model is unavailable offline).
- **Deterministic Algorithms**: Capability keyword routing (`general_chat` fallback), Knowledge Delta overlap/conflict checks, Information Debt gap extraction, Outcome Closure state transitions, PII masking, and all four SIM Shield safety engines run deterministically in Python.
- **Privacy-Preserving Context Minimisation**: When Shield calls Ollama for an explanation, `llm_context.py` sends only enumerated indicator codes, assessment tier, relative message positions, speaker roles, and privacy category labels—never raw user text or personal identifiers.

---

## Technology Stack

| Category | Technologies & Verified Versions | Purpose |
| :--- | :--- | :--- |
| **Frontend** | React `18.3.1`, TypeScript `5.7.2`, Vite `6.0.6`, Tailwind CSS `3.4.17`, Lucide React, Framer Motion | Conversational UI, theme tokens, lazy-loaded routes |
| **Backend** | Python `3.11`, FastAPI `0.115.6`, Uvicorn `0.34.0`, Pydantic `2.10.4`, HTTPX `0.28.1` | REST/SSE APIs, validation, security middleware |
| **LLMs** | Ollama (`qwen2.5:3b`), Google Gemini (`gemini-3.1-flash-lite`) | Local-first and consent-gated cloud inference |
| **Embeddings & Search** | `sentence-transformers` `3.3.1` (`all-MiniLM-L6-v2`), `faiss-cpu` `1.9.0.post1`, `scikit-learn` `1.6.0` | Semantic similarity search with offline fallback |
| **Database & Graph** | SQLite, SQLAlchemy `2.0.36`, NetworkX `3.4.2` | Persistent user memory, goals, and concept graphs |
| **OCR & Documents** | `tesseract.js` `7.0.0` (ENG/TAM WASM), `pypdf` `5.1.0` | Offline screenshot OCR and in-memory PDF extraction |
| **Testing** | Pytest `8.3.4`, `pytest-asyncio` `0.25.0`, Playwright Chromium | Automated regression, isolation, and UI checks |

---

## Installation and Configuration

### Windows Quick Start

```cmd
Setup_SIM_AI.cmd
Start_SIM_AI.cmd
```

Stop the local server cleanly with `Stop_SIM_AI.cmd`.

### Manual Setup

```bash
# 1. Backend
cd backend
python -m venv venv
venv\Scripts\activate          # or: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
ollama pull qwen2.5:3b

# 2. Frontend
cd ../frontend
npm install
npm run build

# 3. Start locally
cd ../backend
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000`. For full setup details, optional Gemini configuration, and troubleshooting, see [docs/INSTALLATION.md](docs/INSTALLATION.md). For Vercel frontend deployment, see [VERCEL_DEPLOYMENT.md](VERCEL_DEPLOYMENT.md).

---

## Usage

1. **Standard Chat (`SIM Intelligence`)**: Ask any question directly in the composer using **SIM Local** (`qwen2.5:3b`) or **SIM Cloud** (Gemini, when enabled and consented).
2. **Saved Content & Semantic Search**: Upload `.txt`, `.md`, or `.pdf` notes or save URLs in **Saved Content** and search by meaning.
3. **My Goals**: Explicitly add personal goals with optional steps/constraints and confirm completion yourself.
4. **SIM Shield**: Switch to **SIM Shield** in the top toggle to inspect suspicious text, screenshots, PDFs, or WhatsApp exports ephemerally. Use **Clear & Exit** anytime or wait for the 120-second auto-expiry.

---

## Privacy and Security

- Loopback-only default binding (`127.0.0.1:8000`) with strict `Host`/`Origin` validation and `X-Shield` CSRF tokens on Shield routes.
- `Cache-Control: no-store`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY`, and `X-Content-Type-Options: nosniff` headers.
- Strict separation between Standard persistence and Shield ephemeral processing.
- **Honest Boundary**: In-app cleanup cannot guarantee erasure from OS virtual memory/swap, system clipboard history, original user files, or third-party browser extensions.

See [SECURITY.md](SECURITY.md) and [docs/PRIVACY.md](docs/PRIVACY.md) for details.

---

## Testing and Evaluation

- **Backend Automated Suite**: `54 passed, 1 third-party DeprecationWarning` (`pytest -v -W default`) covering APIs, dynamic goal isolation, hybrid routing, Shield CSRF/PII/LLM allowlist, attachment isolation, and scheduler reliability.
- **Frontend Build**: `tsc -b && vite build` passed cleanly (`15.27s`).
- **Synthetic Safety Evaluation**:
  - 120-case Phase 5 dev set: Precision `1.0000`, Recall `1.0000`, F1 `1.0000`, Urgent Recall `1.0000`.
  - 150-case held-out multilingual set (50 EN / 50 TA / 50 Tanglish): Precision `0.9691`, Recall `0.9895`, F1 `0.9792`, Urgent Recall `0.9778`, Urgent FP `0`.
- **Reference Latency (8 GB RAM CPU-only laptop)**: Gemini smoke check `1.54 s`; Ollama `qwen2.5:3b` Shield explanation `26.72 s – 34.22 s`; two-image offline OCR `1.42 s`.

See [docs/EVALUATION.md](docs/EVALUATION.md) for full methodology and disclaimers.

---

## Project Structure

```text
SIM-AI/
├── .github/                  # Issue templates, PR template, CI workflow
├── backend/                  # FastAPI app, engines, providers, schemas, pytest suite
├── frontend/                 # React + TypeScript + Vite UI & offline OCR assets
├── demo/                     # Synthetic demonstration fixtures
├── docs/
│   ├── assets/               # Custom SVG banner, logo & social preview
│   ├── diagrams/             # 14 Mermaid architecture & data-flow diagrams
│   ├── screenshots/final/    # Verified Royal Purple & Pearl White UI captures
│   ├── ARCHITECTURE.md
│   ├── EVALUATION.md
│   ├── INSTALLATION.md
│   ├── PRIVACY.md
│   └── SCREENSHOTS.md
├── Setup_SIM_AI.cmd          # Windows one-step setup
├── Start_SIM_AI.cmd          # Windows local launcher
├── Stop_SIM_AI.cmd           # Windows server shutdown
├── vercel.json               # Vercel frontend build & header configuration
├── VERCEL_DEPLOYMENT.md      # Vercel + hosted backend deployment guide
├── CONTRIBUTING.md
├── SECURITY.md
├── CHANGELOG.md
└── README.md
```

---

## Known Limitations

- **CPU Inference Speed**: On 8 GB RAM CPU-only hardware, `qwen2.5:3b` explanations take `~27–34s`.
- **Dark-Mode Tamil OCR**: Offline `tesseract.js` Tamil accuracy drops on low-contrast dark-mode screenshots (`~53%` observed); an editable OCR review step is provided before analysis.
- **Synthetic Safety Evaluation**: Safety metrics are measured on synthetic datasets and do not guarantee real-world threat coverage.
- **Single-Host Local SQLite**: Local persistence is designed for single-user local execution rather than multi-tenant cloud scaling.

---

## Future Enhancements

- Optional user-managed encrypted local backup export/import for Saved Content and Goals.
- Improved dark-mode contrast preprocessing for Tamil & Tanglish OCR.
- Multi-user authentication and managed database support for hosted deployments.

---

## Documentation

- [Architecture Overview](docs/ARCHITECTURE.md) & [Mermaid Diagrams](docs/diagrams/)
- [Installation & Getting Started](docs/INSTALLATION.md)
- [Privacy & Security Architecture](docs/PRIVACY.md) & [Security Policy](SECURITY.md)
- [Evaluation & Test Metrics](docs/EVALUATION.md)
- [Full Screenshot Gallery](docs/SCREENSHOTS.md)
- [API Reference](docs/API.md)
- [Vercel Deployment Guide](VERCEL_DEPLOYMENT.md)
- [GitHub Repository Setup Checklist](GITHUB_REPOSITORY_SETUP.md)

---

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening an issue or pull request.

---

## Author

**D. Mithesh**  
Master of Computer Applications — Specialisation in Generative Artificial Intelligence  
SRM Institute of Science and Technology, Ramapuram Campus

**Areas of Interest**: Generative Artificial Intelligence · Large Language Models · Machine Learning · Natural Language Processing · Privacy-Preserving AI · Full-Stack Development

---

## License Status

**No software license has been assigned yet.** All rights are currently reserved by the project owner pending final license selection prior to public release.
