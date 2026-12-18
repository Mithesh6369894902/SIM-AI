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
  <img src="https://img.shields.io/badge/SQLite%20%2F%20PostgreSQL-SQLAlchemy%202.0-4C1D95?style=flat-square" alt="SQLAlchemy" />
</p>

<p align="center">
  <a href="#project-overview">Overview</a> ·
  <a href="#sim-intelligence">SIM Intelligence</a> ·
  <a href="#sim-shield">SIM Shield</a> ·
  <a href="#application-screenshot-showcase">Screenshots</a> ·
  <a href="#system-architecture">Architecture</a> ·
  <a href="#installation">Installation</a> ·
  <a href="#privacy-architecture">Privacy</a> ·
  <a href="#testing-and-evaluation">Evaluation</a>
</p>

---

## Project Overview

**SIM AI** (*Social Media Intelligence Mechanisms*) is a privacy-conscious conversational intelligence platform designed to help people understand social media content, retrieve valuable information, manage personal knowledge, and recognise potentially harmful digital interactions.

The platform combines large language models, semantic retrieval, contextual conversation analysis, and privacy-preserving safety mechanisms through two dedicated experiences: **SIM Intelligence** and **SIM Shield**.

Its hybrid architecture supports local AI inference, consent-based cloud intelligence, and browser-local safety analysis across desktop and mobile interfaces. *(Cloud deployment configuration is prepared in-repo and pending live external deployment verification.)*

---

## Homepage Screenshot

<p align="center">
  <img src="docs/screenshots/final/01_homepage.png" alt="SIM AI Royal Purple and Pearl White Homepage" width="90%" />
</p>

---

## Real-World Problem Statement

- **Forgotten saved content & lost context**: Useful posts, tutorials, and links pile up without semantic recall.
- **Repeated information & searching**: Users re-read concepts they already encountered.
- **Contradictory advice & incomplete tutorials**: Conflicting claims and missing prerequisites stall learning.
- **Information overload & unnecessary scrolling**: Feeds obscure actionable steps.
- **Forgotten personal intentions**: Long-term objectives lose continuity unless tracked explicitly.
- **Misunderstood conversations & digital threats**: Gradual psychological coercion, exposure blackmail, cumulative privacy leaks, and social-engineering scams develop across multiple messages.

> **Scope**: SIM AI analyses only content, messages, screenshots, or documents explicitly provided or saved by the user. It does **not** automatically monitor third-party social media accounts.

---

## Proposed Solution

SIM AI separates **persistent personal knowledge management** (**SIM Intelligence**) from **ephemeral digital safety inspection** (**SIM Shield**) across both local desktop and cloud-hosted architectures.

---

## SIM Intelligence

- Neutral `general_chat` routing for everyday conversation, with 15 optional social media intelligence capabilities.
- Semantic retrieval (`all-MiniLM-L6-v2` + FAISS locally; lightweight cosine/lexical retrieval in low-RAM cloud mode).
- Knowledge Delta (repeated, new, complementary, conflicting concepts) and Information Debt (missing steps, unanswered questions).
- NetworkX Knowledge Graph and Insights dashboard scoped strictly per authenticated user.

---

## SIM Shield

- Isolated React component tree and dedicated local-only backend/browser pipeline.
- **In Cloud & Offline Modes**, SIM Shield executes **100% in browser memory** (`browserShieldEngine.ts` + offline `tesseract.js` WASM OCR + Canvas metadata stripping) with zero calls to cloud servers or Gemini.
- **120-second** automatic result expiry and immediate **Clear & Exit** reset.

| Feature | SIM Intelligence | SIM Shield |
| :--- | :--- | :--- |
| **Storage** | Persistent SQLite (local) or PostgreSQL (cloud) | Ephemeral browser/process memory only |
| **Cloud AI (Gemini)** | Optional after explicit user consent | **Prohibited** (never sent to cloud AI) |
| **Local AI (Ollama)** | Supported in Local Mode (`qwen2.5:3b`) | Optional local-only explanation via strict allowlist |
| **Result Lifecycle** | Retained per user until deleted | Auto-expires in 120s + Clear & Exit |

---

## Four Safety Engines

1. **SIM MindGuard**: Detects emotional coercion, guilt pressure, secrecy demands, isolation attempts, and repeated boundary pressure after refusal.
2. **SIM ThreatGuard**: Detects explicit threats, exposure/reputation blackmail, sextortion framing, and immediate physical safety risks.
3. **SIM PrivacyGuard**: Tracks cumulative exposure of personal identifiers, phones, emails, credentials, and locations across messages.
4. **SIM FraudGuard**: Flags advance-fee/internship scams, OTP/credential requests, and suspicious payment urgency across English, Tamil, and Tanglish.

*These deterministic engines provide heuristic safety indicators and are not a clinical, legal, or independently certified security authority.*

---

## Hybrid LLM Architecture

- **Local Mode (`SIM_RUNTIME_MODE=local`)**: Uses Ollama (`qwen2.5:3b`) and SQLite locally without internet requirements.
- **Cloud Mode (`SIM_RUNTIME_MODE=cloud`)**: Uses Google Gemini (`gemini-3.1-flash-lite`) via FastAPI after explicit user consent, with per-user daily quotas (`DAILY_CLOUD_REQUEST_LIMIT`). Ollama is disabled in cloud mode (`"Local AI is available in the desktop/local setup."`).

---

## Dynamic User-Defined Goals

- Zero predefined, demonstration, or template goals on fresh installation.
- No `"Link goal"` dropdown in the chat composer; ordinary chats never inject unrelated goals.
- Users create, edit, and confirm their own natural-language goals exclusively on **My Goals**.

---

## Mobile and PWA Functionality

- Installable Progressive Web App (`manifest.webmanifest`, `192×192` & `512×512` icons, static-only `sw.js`).
- Responsive layouts verified across 8 viewports (`360×800` to `1920×1080`).
- Works offline after reload for the cached UI shell and on-device SIM Shield; displays an honest offline banner explaining that Cloud AI requires internet.

---

## Application Screenshot Showcase

| Registration (`AuthGateModal`) | Empty `My Goals` (Zero Demo Goals) |
| :---: | :---: |
| ![Registration](docs/screenshots/final/02_registration.png) | ![My Goals](docs/screenshots/final/20_intention_tracker.png) |

| Offline Mode & On-Device Shield | Dark Theme |
| :---: | :---: |
| ![Offline Shield](docs/screenshots/final/25_offline_mode.png) | ![Dark Theme](docs/screenshots/final/27_dark_theme.png) |

| Mobile Homepage (`390×844`) | Mobile SIM Shield (`390×844`) |
| :---: | :---: |
| ![Mobile Homepage](docs/screenshots/final/24_mobile_homepage.png) | ![Mobile Shield](docs/screenshots/final/26_mobile_shield.png) |

| Saved Content & Semantic Search | Knowledge Graph |
| :---: | :---: |
| ![Saved Content](docs/screenshots/final/18_content_memory.png) | ![Knowledge Graph](docs/screenshots/final/22_knowledge_graph.png) |

See [docs/SCREENSHOTS.md](docs/SCREENSHOTS.md) for the full gallery.

---

## System Architecture

```mermaid
flowchart TB
    User["User (Desktop / Mobile PWA)"] --> Frontend["React + TypeScript + Vite UI"]
    Frontend -->|"Cloud & Offline Shield (On-Device)"| BrowserShield["browserShieldEngine.ts + Tesseract.js OCR"]
    Frontend -->|"/api/* (Auth + Standard Mode)"| Backend["FastAPI Backend"]

    subgraph LocalOrCloud["Dual Runtime Backend"]
        Backend --> Auth["PBKDF2 Auth & HttpOnly Sessions"]
        Backend --> Orch["Orchestrator & Dynamic Goals"]
        Orch --> DB["SQLite (Local) / PostgreSQL (Cloud)"]
        Orch -->|"Local Mode"| Ollama["Ollama (qwen2.5:3b)"]
        Orch -->|"Cloud Mode (Consented)"| Gemini["Google Gemini API"]
    end

    style BrowserShield fill:#EDE9FE,stroke:#4C1D95,color:#1C1925
    style LocalOrCloud fill:#F5F3FF,stroke:#6D28D9,color:#1C1925
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [`docs/diagrams/`](docs/diagrams/) for detailed diagrams.

---

## AI Processing Workflow

- **Pretrained LLM Inference**: Ollama (`qwen2.5:3b`) and Gemini (`gemini-3.1-flash-lite`) perform response generation via streaming SSE. No custom foundation model training is performed.
- **Semantic Embeddings & Retrieval**: `all-MiniLM-L6-v2` + FAISS locally; lightweight cosine/lexical retrieval in cloud mode.
- **Deterministic Engines**: Capability routing, Knowledge Delta, Information Debt, PII masking, and all four Shield safety engines run deterministically.

---

## Technology Stack

| Layer | Verified Technologies |
| :--- | :--- |
| **Frontend & PWA** | React `18.3.1`, TypeScript `5.7.2`, Vite `6.0.6`, Tailwind CSS `3.4.17`, Web App Manifest, Service Worker |
| **Backend & Auth** | Python `3.11`, FastAPI `0.115.6`, SQLAlchemy `2.0.36`, Alembic `1.14.1`, PBKDF2-HMAC-SHA256, Pydantic `2.10.4` |
| **Databases** | SQLite (Local Mode), PostgreSQL via `psycopg` (Cloud Mode) |
| **AI & Retrieval** | Ollama (`qwen2.5:3b`), Google Gemini (`gemini-3.1-flash-lite`), `sentence-transformers` `3.3.1`, `faiss-cpu` `1.9.0` |
| **OCR & Testing** | `tesseract.js` `7.0.0`, `pypdf` `5.1.0`, Pytest `8.3.4`, Playwright Chromium |

---

## Installation

- **Local Windows Quick Start**: Run `Setup_SIM_AI.cmd` then `Start_SIM_AI.cmd` (stop with `Stop_SIM_AI.cmd`).
- **Manual Local & Cloud Setup**: See [docs/INSTALLATION.md](docs/INSTALLATION.md) and [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

---

## Environment Configuration

Copy `backend/.env.example` to `backend/.env` (and `frontend/.env.example` to `frontend/.env` for separate frontend hosting). Never commit `.env` files or API keys. See [docs/CONFIGURATION.md](docs/CONFIGURATION.md).

---

## Usage

1. Chat naturally in **SIM Intelligence** using **SIM Local** or consented **SIM Cloud**.
2. Save notes/documents in **Saved Content** and define personal objectives in **My Goals**.
3. Switch to **SIM Shield** to inspect suspicious text, screenshots, or WhatsApp exports ephemerally.

---

## Privacy Architecture

- Standard Mode data is isolated per authenticated `user_id` in cloud mode.
- SIM Shield never writes to SQLite/PostgreSQL/FAISS/caches and never sends inputs to Gemini.
- In-app cleanup cannot guarantee erasure from OS RAM/swap, clipboard history, or browser extensions. See [docs/PRIVACY.md](docs/PRIVACY.md) and [SECURITY.md](SECURITY.md).

---

## Testing and Evaluation

- **Backend Regression Suite**: `60 passed, 1 third-party warning` (`starlette/testclient.py`) in `33.67s`.
- **Frontend Production Build**: `tsc -b && vite build` passed in `14.12s`.
- **Responsive Viewports**: `8` viewports (`360×800` to `1920×1080`) verified with zero horizontal overflow; PWA offline reload & canary isolation verified in Playwright Chromium.
- **Synthetic Shield Evaluation (`150` total labelled cases / `68` distinct inputs)**:
  - **150-case set**: Python Shield F1 `0.9792`, Browser Shield F1 `0.9222`, Urgent Recall `0.9778` for both engines.
  - **68 distinct inputs**: Python Shield F1 `0.9545`, Browser Shield F1 `0.8750`.
  - *(F1 scores are not overall accuracy; repeated multilingual templates are separated in [docs/SHIELD_PARITY_REPORT.md](docs/SHIELD_PARITY_REPORT.md).)*

---

## Application Limitations

Live PostgreSQL execution, live Docker container build, physical mobile device PWA installation, and production SMTP email delivery are **not verified** locally and remain pending manual cloud deployment. Browser-local PDF extraction is disabled in Cloud Mode, and dark-mode Tamil OCR accuracy is limited (`~53%`). See [docs/KNOWN_LIMITATIONS.md](docs/KNOWN_LIMITATIONS.md).

---

## Deployment Documentation

- [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) · [docs/CLOUD_DEPLOYMENT.md](docs/CLOUD_DEPLOYMENT.md) · [docs/VERCEL_DEPLOYMENT.md](docs/VERCEL_DEPLOYMENT.md) · [docs/RENDER_DEPLOYMENT.md](docs/RENDER_DEPLOYMENT.md) · [docs/POSTGRESQL_SETUP.md](docs/POSTGRESQL_SETUP.md)

---

## Future Improvements

- Live PostgreSQL + Docker CI verification and production SMTP email provider setup.
- Enhanced dark-mode contrast preprocessing for Tamil/Tanglish OCR.

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

---

## Author

**D. Mithesh**  
Master of Computer Applications — Generative Artificial Intelligence  
SRM Institute of Science and Technology, Ramapuram Campus

**Technical Interests**: Generative AI · Large Language Models · Machine Learning · Natural Language Processing · Privacy-Preserving AI · Full-Stack Development

---

## License Status

**No open-source software license has been assigned yet.** The project owner will select and add a license manually prior to or during publication.
