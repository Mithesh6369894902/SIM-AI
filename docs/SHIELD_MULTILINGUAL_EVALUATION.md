# SIM Shield — Multilingual Evaluation (Browser-Local Engine)

Per-language breakdown on the 150-case synthetic held-out dataset (`browserShieldEngine.ts`):

| Language | Cases | Precision | Recall | F1-Score | Urgent Recall | Urgent FP |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **English** | `50` | `0.9200` | `0.7667` | `0.8364` | `0.9000` | `1` |
| **Tamil** | `50` | `1.0000` | `0.8333` | `0.9091` | `1.0000` | `0` |
| **Tanglish** | `50` | `1.0000` | `1.0000` | `1.0000` | `1.0000` | `5` |

> **Limitation**: Synthetic templates cannot capture all real-world slang, regional dialects, or adversarial phrasing.
