# Security & Privacy Policy

## Supported Scope

This repository contains the **SIM AI** (`Social Media Intelligence Mechanisms`) application:
- **SIM Intelligence**: Local-first conversational memory, semantic retrieval, and optional consent-based Google Gemini integration.
- **SIM Shield**: Ephemeral, local-only digital safety analysis, PII masking, and offline OCR.

## Security Architecture Summary

- **Loopback Default**: Local execution binds to `127.0.0.1:8000` with strict `Host` and `Origin` checks on Shield endpoints.
- **CSRF & Rate Limiting**: Shield routes require short-lived `X-Shield` tokens (`300s` TTL), bounded request sizes (`32 KB` JSON / `10 MB` attachments), and sliding-window rate limiting.
- **Cloud Isolation**: SIM Shield blocks cloud providers server-side (`SHIELD_CLOUD_ENABLED=false`). Optional local explanations pass only minimized, enumerated indicator metadata to Ollama.
- **Honest Erasure Boundary**: Application-level `Clear & Exit` and `120s` auto-expiry clear in-app state, but cannot guarantee physical erasure from OS virtual memory, clipboard history, or external browser extensions.

## Reporting a Vulnerability

If you discover a security or privacy issue:

1. **Do not** open a public GitHub issue containing exploit details, credentials, or sensitive data.
2. Report the vulnerability privately through the repository's **GitHub Security Advisories** tab once published, or contact the project maintainer directly.
3. Include steps to reproduce using synthetic test inputs only.

## Credential Hygiene

Never commit `.env`, API keys, SQLite databases (`*.db`), or personal conversation exports. If an API key is ever exposed in a commit, rotate the credential immediately in the provider console.
