# SIM AI — Responsive & Mobile Verification

Verified viewports in Playwright Chromium:
- `360×800`, `390×844`, `412×915` (Mobile portrait)
- `768×1024`, `1024×768` (Tablet)
- `1366×768`, `1440×900`, `1920×1080` (Laptop & Desktop)

Checks confirmed: zero horizontal overflow (`scrollWidth <= clientWidth`), slide-out mobile drawer, accessible sticky composer, and no console errors. Physical iOS/Android hardware testing is pending manual deployment.
