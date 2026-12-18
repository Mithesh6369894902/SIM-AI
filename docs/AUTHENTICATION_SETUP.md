# SIM AI — Authentication & Multi-User Isolation Setup

- **Password Hashing**: Standard `PBKDF2-HMAC-SHA256` (`260,000` iterations, 16-byte random salt, constant-time `hmac.compare_digest`).
- **Sessions**: Server-side `user_sessions` table storing HMAC-SHA256 hashed tokens (`sim_session` `HttpOnly` cookie, `Secure` & `SameSite=None` in `APP_ENV=production`).
- **Brute-Force Protection**: Locks after `10` failed attempts per IP+email within `300s` (`HTTP 429`).
- **Data Ownership**: Every `Conversation`, `SavedContent`, `Intention`, and `KnowledgeDeltaRecord` is filtered by `owner_id` on every backend query.
- **Required Env Vars in Cloud**: Set `SIM_RUNTIME_MODE=cloud`, `SIM_REQUIRE_AUTH=true`, `APP_ENV=production`, and a strong random `AUTH_SECRET_KEY`.
