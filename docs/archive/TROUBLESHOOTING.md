# SIM AI Troubleshooting Guide

- **Ollama shows Offline**: Run `ollama serve` and confirm `ollama list` includes `qwen2.5:3b`.
- **SIM Cloud returns 403 / Disabled**: Ensure `SIM_CLOUD_ENABLED=true` and `GEMINI_API_KEY` are set in `backend/.env`, and approve the Cloud Consent modal in Chat.
- **Port 8000 already in use**: Run `Stop_SIM_AI.cmd` and then `Start_SIM_AI.cmd`.
- **Tamil OCR misreads characters**: Dark-mode Tamil script has limited LSTM accuracy (`53%`). Use the editable review box in Shield to correct or type Tamil text before clicking **Mask PII & Analyze Safety**.
