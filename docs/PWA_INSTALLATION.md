# SIM AI — Mobile & Desktop PWA Installation

SIM AI includes a Web App Manifest (`/manifest.webmanifest`), `192×192` / `512×512` icons, and a static-only Service Worker (`/sw.js`).

- **Android (Chrome / Edge)**: Open the deployed HTTPS URL -> tap **Install App** in the header or browser menu -> **Add to Home screen / Install app**.
- **iPhone / iPad (Safari)**: Open the URL in Safari -> tap **Share** -> **Add to Home Screen**.
- **Windows / macOS (Chrome / Edge)**: Click the **Install** icon in the address bar or **Install App** in the top header.

## Offline Behavior
- Cached UI shell and on-device **SIM Shield** (including offline `tesseract.js` OCR) continue to work offline.
- **SIM Cloud (Gemini)** requires an active internet connection; when offline, an honest status banner is shown.
- Private conversations, auth sessions, and Shield inputs are **never** cached by `sw.js`.
