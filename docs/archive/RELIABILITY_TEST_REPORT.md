# Phase 8 Reliability, Warning & Privacy Regression Report

## 1. Backend Warning Investigation
1. **Application Warning (Fixed)**:
   - Message: `RuntimeWarning: coroutine 'to_thread' was never awaited`
   - Origin: `backend/tests/test_shield_privacy.py` (`test_shield_benign_message_and_timeout_error_sanitization`), where mocking `asyncio.wait_for` left the inner `asyncio.to_thread(...)` coroutine unawaited.
   - Fix: Closed the passed coroutine inside the async mock helper (`coro.close(); raise ...`).
2. **External Dependency Warning (Documented)**:
   - Message: `DeprecationWarning: The anyio.abc.BlockingPortal alias is deprecated, use anyio.from_thread.BlockingPortal instead.`
   - Origin: `starlette/testclient.py:40` (external package). Not suppressed globally; upgrading `starlette`/`fastapi` to a newer compatible release resolves this upstream.

## 2. Test Results
- **Backend Pytest Suite**: `42 passed, 1 warning in 9.86s` (`backend/tests/test_phase8_reliability.py` + all 37 prior tests).
- **Privacy Regression**: Verified 20 consecutive Shield `token` + `analyze` cycles with synthetic canary `CANARY_LOOP_PHASE8_9912`, `no-store` cache headers, and zero leakage into `/api/conversations` or `/api/content`.
- **Browser & Network Isolation**: Verified `console_errors: []`, `external_urls: []`, zero horizontal overflow (`1920x1080`, `1366x768`, `390x844`), and `87.1 ms` Emergency Clear & Exit.
- **Not Production-Ready Disclaimer**: Passing synthetic tests does not imply production readiness; CPU-only LLM latency (`~34s`), `eng+tam` Tamil script OCR accuracy, and OS-level RAM/clipboard persistence remain known limitations.
