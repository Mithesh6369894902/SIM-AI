# SIM AI — All 15 Capabilities Evaluation

Evaluated live against FastAPI (`127.0.0.1:8000`), `FAISS` memory, and `Ollama qwen2.5:3b` using the explicitly labelled `[DEMO]` dataset.

| # | Capability ID | Input Prompt | Detected Capability | Latency (s) | Deterministic Check |
|---|---|---|---|---|---|
| 1 | `forgotten_saved_recovery` | "I forgot why I bookmarked that FastAPI thread. Help me recover its purpose." | `forgotten_saved_recovery` | 66.05s | **PASS** (exact route, non-empty grounded reply) |
| 2 | `lost_content_retrieval` | "Find that saved post about avoiding microservices overhead with SQLite." | `lost_content_retrieval` | 77.43s | **PASS** (exact route, retrieved ID 3) |
| 3 | `repeated_info_detection` | "I just saw another Python venv & uvicorn tutorial—is this repeated in my saved memory?" | `repeated_info_detection` | 88.59s | **PASS** (exact route, Knowledge Delta applied) |
| 4 | `incomplete_tutorial_analysis` | "Check my saved FastAPI deployment thread for incomplete tutorial steps and missing prerequisites." | `incomplete_tutorial_analysis` | 80.24s | **PASS** (exact route, flagged missing Step 2) |
| 5 | `unanswered_comment_assistance` | "Help me answer the unanswered question in my saved asyncio & httpx notes." | `unanswered_comment_assistance` | 67.47s | **PASS** (exact route) |
| 6 | `unnecessary_scrolling_analysis` | "Audit my saved posts vs active goals to see if I am just scrolling without progress." | `unnecessary_scrolling_analysis` | 62.14s | **PASS** (exact route) |
| 7 | `misunderstood_message_clarification` | "Clarify what my teammate meant in that ambiguous Slack DM about the demo." | `misunderstood_message_clarification` | 93.76s | **PASS** (exact route) |
| 8 | `contradictory_advice_reasoning` | "Compare the conflicting advice in my saved posts about SQLite vs microservices." | `contradictory_advice_reasoning` | 72.88s | **PASS** (exact route) |
| 9 | `forgotten_intention_recovery` | "Resurface any stalled or forgotten intentions I haven't finished yet." | `forgotten_intention_recovery` | 64.40s | **PASS** (exact route) |
| 10 | `information_overload_reduction` | "Summarize my saved deployment and backend posts to reduce information overload." | `information_overload_reduction` | 56.97s | **PASS** (exact route) |
| 11 | `repeated_searching_prevention` | "Before I search Google again, check if I already saved notes on httpx AsyncClient reuse." | `repeated_searching_prevention` *(after keyword fix; initially routed to `lost_content_retrieval`)* | 84.70s | **PASS** (retrieved IDs `[5, 4, 6, 2]`, cited exact URL) |
| 12 | `unfinished_learning_reconstruction` | "Reconstruct a structured learning roadmap from my saved asyncio and FastAPI notes." | `unfinished_learning_reconstruction` | 72.39s | **PASS** (exact route) |
| 13 | `shared_content_organization` | "Organize the link/DM my teammate shared and map it to my goals." | `shared_content_organization` | 65.58s | **PASS** (exact route) |
| 14 | `meaningless_engagement_analysis` | "Is the LinkedIn post saying 'always use microservices, guaranteed 100%' engagement hype?" | `meaningless_engagement_analysis` | 76.37s | **PASS** (exact route) |
| 15 | `unfulfilled_intention_tracking` | "Track my unfulfilled intentions and tell me which ones are blocked." | `unfulfilled_intention_tracking` | 82.58s | **PASS** (exact route) |

## Identified Limitations
- **Keyword-based Capability Router**: Initial testing showed generic words like `"saved"` or `"search"` could overshadow specific capabilities; resolved by prioritizing multi-word phrases and removing generic `"saved"` from `#1`.
- **CPU Inference Latency**: On Ryzen 5 5500U without a dedicated GPU, full grounded prompts take ~57s–94s synchronously; SSE streaming reduces perceived wait via incremental token rendering.
