# SIM AI — Hosting Cost Breakdown

| Component | Recommended Free / Starter Option | Trade-offs & Limits |
| :--- | :--- | :--- |
| **Frontend + PWA** | Vercel (Hobby) | Free; bandwidth/build limits; commercial use requires Pro |
| **Backend API** | Render (Free Web Service) / Railway | Free tier sleeps on idle (cold start); 512 MB RAM |
| **Database** | Neon / Supabase PostgreSQL (Free) | Free storage/compute quotas; pause/limits on inactivity |
| **Cloud LLM** | Google Gemini API (`gemini-3.1-flash-lite`) | Free tier rate-limited; paid pay-as-you-go optional |
| **SIM Shield & OCR** | Browser-local (`0` server cost) | Runs entirely on the user's device |
