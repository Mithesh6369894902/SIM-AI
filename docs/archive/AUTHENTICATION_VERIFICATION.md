# SIM AI — Authentication Verification (Phase 12E)

Verified via `backend/tests/test_phase11_cloud_auth.py` and `backend/tests/test_phase12_complete.py`:
- Registration, login, duplicate email (`409`), wrong password (`401`), and unauthenticated rejection (`401` in cloud mode).
- Single-use expiring email verification tokens (`/api/auth/request-verification`, `/api/auth/verify-email`) with mock email outbox.
- Anti-enumeration forgot password (`/api/auth/forgot-password`), single-use password reset (`/api/auth/reset-password`) revoking all active sessions, and `/api/auth/logout-all`.
- Profile update (`PATCH /api/auth/me`), JSON export (`GET /api/auth/export`), and account deletion (`DELETE /api/auth/me`).
- Production SMTP email delivery requires external SMTP credentials (`EMAIL_PROVIDER=smtp`).
