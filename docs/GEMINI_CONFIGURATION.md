# SIM AI — Google Gemini Configuration

1. Create an API key in Google AI Studio.
2. Set `GEMINI_API_KEY=<your-key>` and `SIM_CLOUD_ENABLED=true` in your backend environment (`backend/.env` locally or Render Environment Variables in cloud).
3. Keep `GEMINI_MODEL=gemini-3.1-flash-lite` and `GEMINI_TIMEOUT_SECONDS=30`.
4. Control per-user usage via `DAILY_CLOUD_REQUEST_LIMIT=50` (resets daily UTC).
5. **Privacy**: Gemini is never used for SIM Shield (`SHIELD_CLOUD_ENABLED=false`), and `GEMINI_API_KEY` is never exposed to the browser or `/api/providers/status`.
