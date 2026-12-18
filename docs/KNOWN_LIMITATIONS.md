# SIM AI — Known Limitations (Phase 12)

1. **Docker / Live PostgreSQL Not Executed Locally**: Docker CLI (`29.10.1`) is installed, but the Docker Desktop daemon was not running, so live container build and live PostgreSQL execution are **NOT VERIFIED** locally.
2. **Email Delivery**: Uses an in-memory mock outbox by default; real email verification/password reset requires production SMTP credentials.
3. **Cross-Domain Cookie Behavior**: When Vercel (`*.vercel.app`) and Render (`*.onrender.com`) use different root domains, Safari ITP may block third-party `SameSite=None` cookies unless a custom domain or same-origin `/api` proxy is used.
4. **CPU-Only Local LLM & Dark-Mode Tamil OCR**: `qwen2.5:3b` takes ~27–34s on 8 GB RAM CPU-only hardware; dark-mode Tamil OCR accuracy is ~53%.
5. **Physical Mobile Devices**: Verified in Playwright Chromium viewports (`360×800`–`1920×1080`), not on physical iOS/Android hardware.
6. **Application-Level Shield Erasure**: `Clear & Exit` and 120s auto-expiry cannot guarantee erasure from OS swap/RAM, clipboard history, or browser extensions.
