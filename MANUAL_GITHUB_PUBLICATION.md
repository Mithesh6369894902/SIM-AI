# Manual GitHub Publication Guide (`SIM-AI-GITHUB-READY`)

Follow these manual steps to publish the clean `SIM-AI-GITHUB-READY` folder to GitHub:

1. **Rotate Historical Gemini Key**: Rotate the Gemini API key previously committed in local development commit `d2429ef` via Google AI Studio before making the repository public.
2. **Choose License**: Add your chosen `LICENSE` file inside `SIM-AI-GITHUB-READY/` (or create it on GitHub).
3. **Recommended Repository Metadata**:
   - **Name**: `SIM-AI`
   - **About Description**: `Privacy-conscious conversational AI combining semantic memory, dynamic user-defined goals, hybrid Ollama/Gemini routing, and browser-local social media safety analysis.`
   - **Topics**: `generative-ai`, `llm`, `social-media-intelligence`, `digital-safety`, `privacy-preserving-ai`, `rag`, `semantic-search`, `faiss`, `fastapi`, `react`, `typescript`, `ollama`, `gemini`, `ocr`, `pwa`
4. **Initialize Clean Git History & Push Manually**:
   ```bash
   cd SIM-AI-GITHUB-READY
   git init
   git branch -M main
   git status
   git add .
   git commit -m "feat: initial public release of SIM AI"
   git remote add origin https://github.com/<your-username>/SIM-AI.git
   git push -u origin main
   ```
5. **Upload Social Preview**: In GitHub **Settings -> General -> Social preview**, upload `docs/assets/github-social-preview.png` (`1280 × 640`).
6. **Visibility**: Start **Private** if you want a final hosted check first, or **Public** once the historical key has been rotated and license added.
