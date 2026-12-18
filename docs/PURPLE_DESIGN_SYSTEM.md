# SIM AI Royal Purple & Pearl White Design System

## 1. Colour Tokens (`frontend/src/index.css`)
- **Light Theme (Default)**:
  - `--background: #FFFFFF`, `--background-secondary: #FAFAFC`, `--sidebar-background: #F6F5FA`
  - `--surface: #FFFFFF`, `--surface-hover: #F4F2F9`
  - `--primary: #6D28D9`, `--primary-hover: #5B21B6`, `--primary-active: #4C1D95`, `--accent: #7C3AED`
  - `--lavender: #EDE9FE`, `--lavender-muted: #F5F3FF`
  - `--text-primary: #1C1925`, `--text-secondary: #696575`, `--text-muted: #746F80`
  - `--border: #E8E6EE`, `--border-hover: #D5CFE2`, `--focus-ring: #8B5CF6`
  - `--success: #15803D`, `--warning: #B45309`, `--danger: #C62828`
- **Optional Dark Theme (`.dark`)**:
  - `--background: #121116`, `--sidebar-background: #19171F`, `--surface: #211E29`, `--surface-hover: #292532`
  - `--primary: #A78BFA`, `--primary-hover: #C4B5FD`, `--text-primary: #F5F3FA`, `--text-secondary: #B4AEC1`, `--border: #36313F`

## 2. Typography
- Body & UI: `Inter`, `Nirmala UI` (Unicode Tamil), system sans-serif.
- Headings: `Manrope`, `Inter`, `Nirmala UI`, system sans-serif.
- No external font CDN requests (`external_urls: []`).

## 3. Brand Identity
- Geometric folded-ribbon `S` monogram (`BrandLogo.tsx`, `AssistantAvatar.tsx`, `favicon.svg`).
- Dedicated calm purple shield emblem (`ShieldEmblem.tsx`) used exclusively for SIM Shield.
