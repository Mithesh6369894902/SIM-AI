# Quick Demo Runbook (`demo/DEMO_SCRIPT.md`)

1. Start SIM AI using `Start_SIM_AI.cmd` (opens `http://127.0.0.1:8000/`).
2. In **Settings**, click **Load Demo Dataset** to populate `[DEMO]` bookmarks and intentions.
3. In **SIM Intelligence** (`Chat`), test a semantic query from `demo/sample_inputs/15_scenarios.md` (local `qwen2.5:3b`, or `SIM Cloud` if `SIM_CLOUD_ENABLED=true`).
4. Inspect **Dashboard** and **Knowledge Graph** to show real database-backed analytics.
5. Switch to **SIM Shield** (`Local Processing Only`), upload `demo/sample_screenshots/01_blackmail_threat.png`, `demo/sample_conversations/whatsapp_synthetic_export.txt`, or `demo/sample_documents/fake_internship_offer.pdf`.
6. Review the editable extraction, click **Mask PII & Analyze Safety**, inspect the deterministic `Urgent Safety Concern` / `Elevated Concern` report, optionally click **Explain with SIM AI**, and finish with **Clear & Exit**.
