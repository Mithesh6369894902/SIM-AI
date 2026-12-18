# Known Limitations

1. **CPU-Only LLM Latency**: `qwen2.5:3b` with `keep_alive=0` takes ~34s per Shield explanation on AMD Ryzen 5 5500U CPU due to cold model loading from SSD.
2. **Tamil Script OCR Accuracy**: Mixed `eng+tam` Tesseract LSTM struggles on dark-mode rendered Tamil script (`OCR 53%` in synthetic check). Users must review and manually edit/enter Tamil text before analysis.
3. **Physical Memory / OS Artifacts**: Application-level clearing cannot erase OS swap/pagefiles, OS clipboard history, or user-saved files on disk.
4. **Offline Dependency Audit**: `npm audit` could not reach `registry.npmjs.org` inside the sandboxed environment.
