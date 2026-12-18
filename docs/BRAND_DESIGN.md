# SIM AI — Brand & Visual Design System

- **Project Name**: SIM AI (*Social Media Intelligence Mechanisms*)
- **Official Title**: *SIM AI — A Privacy-Preserving LLM Framework for Contextual Threat Detection, Psychological Manipulation Analysis and Social Media User Protection.*
- **Tagline**: *Speak Freely. Stay Protected.*

## Original Vector Identity
- **Shield + Neural Node Silhouette**: Combines a protective shield perimeter (`#14B8A6`) with connected intelligence nodes (`#5EEAD4`, `#14B8A6`, `#8B5CF6`) on `#070D19` / `#101A2B`.
- **Components**:
  - `frontend/public/favicon.svg`
  - `frontend/src/components/BrandLogo.tsx`
  - `frontend/src/components/AssistantAvatar.tsx`
  - `frontend/src/components/ShieldEmblem.tsx`
  - `frontend/src/components/ModeSwitcher.tsx`
  - `frontend/src/components/PrivacyStatus.tsx`
  - `frontend/src/components/ConnectionStatus.tsx`

## Color Tokens (`frontend/tailwind.config.js`)
| Token | Hex | Usage |
|---|---|---|
| Midnight Background | `#070D19` | Primary dark canvas |
| Sidebar Surface | `#101A2B` | Navigation sidebar, cards, top bar |
| Primary Teal | `#14B8A6` | Primary actions, shield stroke, active accents |
| Mint Accent | `#5EEAD4` | Shield mode highlights, neural node core |
| Secondary Violet | `#8B5CF6` | Intelligence accent node |
| Primary Text | `#F1F5F9` | Headings & primary copy |
| Secondary Text | `#94A3B8` | Metadata & subtle labels |
| Warning | `#F59E0B` | Offline/pending notices |
| Urgent Concern | `#F87171` | Clear & Exit / urgent safety alerts |

## Accessibility
- Supports both dark and light themes (`ThemeContext.tsx`).
- Respects `prefers-reduced-motion` in `frontend/src/index.css`.
- Semantic ARIA roles on `ModeSwitcher` (`tablist`/`tab`), `ShieldComposer` (`status`), and `ShieldSafetyResources` (`aside`).
