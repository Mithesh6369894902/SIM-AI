# SIM AI — LLM Response Performance Optimization Report (Phase 6)

**Hardware**: Windows 11, AMD Ryzen 5 5500U (CPU-only), 16 GB RAM  
**Model**: Ollama `qwen2.5:3b` (`format: "json"`, `temperature: 0.1`)

## Measured Benchmark Comparison (Configs A–D)

| Configuration | `keep_alive` | `load_duration` | `prompt_eval` | `eval_duration` | `eval_count` | `tok/s` | End-to-End | Valid JSON |
|---|---|---|---|---|---|---|---|---|
| **A (Phase 5 Baseline)** | `0` | `9,807.36 ms` | `5,168.06 ms` | `33,060.14 ms` | `156` | `4.72` | `50,906.35 ms` | `true` |
| **B (Compressed Context)** | `0` | `8,448.41 ms` | `3,890.86 ms` | `33,975.39 ms` | `153` | `4.50` | `48,516.12 ms` | `true` |
| **C (Compact + Reduced Budget)** | `0` | `8,351.25 ms` | `3,551.44 ms` | `15,243.16 ms` | `80` | `5.25` | `29,338.17 ms` | `true` |
| **D (Warm Inference)** | `60s` | `34.93 ms` | `230.72 ms` | `23,765.64 ms` | `100` | `4.21` | `26,716.03 ms` | `true` |

## Key Findings
- **Bottleneck Attribution**: Model loading (`~8.4s–9.8s`) accounts for ~19% of cold latency; **65% (`~33s`) is CPU token generation (`eval_duration`)**.
- **Applied Optimization**: Adopted `num_ctx: 768` and `num_predict: 220` while keeping **`keep_alive=0`** as the privacy-preserving default (42% faster in Config C vs A without retaining the model in RAM).
