# SIM AI Final Test & Verification Report (`v1.0.0-internship`)

## 1. Automated Backend Tests
- Command: `backend\venv\Scripts\python.exe -m pytest -v -W default`
- Result: **51 passed, 1 warning (external `starlette/testclient.py:40` `anyio.abc.BlockingPortal`)**.

## 2. Live Inference Smoke Checks
- **Google Gemini (`gemini-3.1-flash-lite`)**: TTFT `1539.4 ms`, Total `1541.7 ms`, valid response.
- **Local Ollama (`qwen2.5:3b`)**: Connected in `48.7 ms`; Shield explanation `34221.5 ms` (`keep_alive=0`).

## 3. Synthetic Safety Classification Summary
- **120-case dev set**: Precision `1.0`, Recall `1.0`, F1 `1.0`, Urgent Recall `1.0`, FPR `0.0`.
- **150-case held-out multilingual set (50 EN / 50 TA / 50 Tanglish)**: Precision `0.9691`, Recall `0.9895`, F1 `0.9792`, Urgent Recall `0.9778`, Urgent FPs `0`.

## 4. Final Verification Matrix
| Feature | Expected Behaviour | Actual Behaviour | Result | Remaining Limitation |
| :--- | :--- | :--- | :---: | :--- |
| Standard Chat + Hybrid Routing | Local Ollama + consented Gemini SSE | Verified via pytest + live smoke | PASS | Cloud requires `SIM_CLOUD_ENABLED=true` |
| Semantic Retrieval | `all-MiniLM-L6-v2+faiss` paraphrase ranking | Verified in `test_phase9_security.py` | PASS | Offline fallback uses hashing |
| Shield Safety & Isolation | Zero DB/FAISS/Cloud writes, 120s clear | Verified with canary tests + Playwright | PASS | Cannot wipe OS RAM/clipboard |
| Screenshot OCR & PDF | Offline `tesseract.js` + `pypdf` RAM | Verified in `test_shield_attachments.py` | PASS | Dark-mode Tamil OCR `53%` |
| Windows Launcher | Loopback `127.0.0.1:8000` startup/stop | `Start_SIM_AI.cmd` / `Stop_SIM_AI.cmd` | PASS | Requires Python 3.11 + Node |
