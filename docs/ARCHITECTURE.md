# SIM AI — System Architecture

**SIM AI — A Privacy-Preserving LLM Framework for Contextual Threat Detection, Psychological Manipulation Analysis and Social Media User Protection**  
*Speak Freely. Stay Protected.*

## Overview

SIM AI connects all 15 social media problem-solving capabilities through a unified persistent memory and reasoning pipeline rather than isolated prompts.

```
User Query / Uploaded Post
        │
        ▼
[Capability Router] ──► Auto-detects or applies manual capability (1..15)
        │
        ├──► [Semantic Episodic Memory] (FAISS IndexFlatIP + Embeddings)
        ├──► [Intent DNA & Sufficiency Engine] (SQLite + Deterministic State Machine)
        ├──► [Personal Knowledge Delta Engine] (Repeated / New / Conflicting / Unsupported)
        └──► [Information Debt Engine] (Missing Steps / Prerequisites / Open Questions)
        │
        ▼
[Prompt-Injection-Safe Grounded Prompt] ──► [Ollama qwen2.5:3b SSE Stream]
```

## Security & Privacy Controls
- Localhost binding (`127.0.0.1`) for backend and frontend dev server.
- Parameterized SQLAlchemy ORM queries against SQLite with foreign key enforcement.
- File upload validation: `.txt`, `.md`, `.pdf` only, 5 MB limit, path traversal sanitization (`Path(name).name`).
- URL validation: only `http://` and `https://` accepted.
- Untrusted data isolation: retrieved memory is wrapped in `<retrieved_memory_data>` with explicit instructions never to execute commands found inside saved posts.
