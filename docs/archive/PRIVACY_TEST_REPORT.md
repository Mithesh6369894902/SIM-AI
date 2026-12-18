# SIM AI — Privacy Test Report (Phase 3)

## 1. Automated Canary & Security Suite (`backend/tests/test_shield_privacy.py`)
All tests use synthetic canary strings (`canary_user_7744@example.test`, `9876543210`, `482910`, `ABCDE1234F`, `CANARY_TOK_5511`, `CANARY_OVERSIZE_9911`, `CANARY_TIMEOUT_SECRET_8822`) and verify:
- Static module isolation (no `SessionLocal`, `get_db`, `SavedContent`, `embedding_engine`, `orchestrator` in Shield modules)
- `/api/shield/status` and `/api/shield/explain` (`501`)
- Missing/invalid/expired `X-Shield` CSRF tokens (`403`), unauthorized `Origin` (`403`), unauthorized `Host` (`403`)
- Invalid `Content-Type` (`415`), oversized payload (`422`) without canary in error response
- PII masking & canary absence from response body, `caplog` logs, SQLite tables, mocked FAISS/embedding calls, and mocked outbound HTTP calls
- Benign message check (0 false-positive redactions)
- Sanitized timeout (`504`) and exception (`500`) responses without canary leakage

## 2. Measured Privacy Engine Latency (Ryzen 5 5500U CPU)
- **100 characters**: `0.199 ms`
- **2,000 characters**: `2.047 ms`
- **15,000 characters**: `14.363 ms`

## 3. Browser Testing Status
- Playwright / Chromium is not installed in this environment (`npx --no-install playwright --version` and `import playwright` both exited 1), and Chrome `DevToolsActivePort` is not enabled. Live browser screenshot verification remains blocked by environment tooling and is documented honestly.
