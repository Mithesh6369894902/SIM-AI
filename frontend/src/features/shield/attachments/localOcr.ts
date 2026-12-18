/**
 * Browser-local Web Worker OCR using locally bundled Tesseract.js assets (/ocr/*).
 * Zero CDN requests, zero IndexedDB caching (cacheMethod: 'none'), prompt worker termination.
 */

import type { Worker } from "tesseract.js";

export type OcrLanguage = "eng" | "tam" | "eng+tam";

let activeWorker: Worker | null = null;

export interface OcrExtractionResult {
  text: string;
  confidence: number;
  lowConfidenceWarning: string | null;
  durationMs: number;
}

async function preprocessImageToBlob(file: File, preserveGrayscaleOnly = false): Promise<Blob> {
  const url = URL.createObjectURL(file);
  try {
    const img = await new Promise<HTMLImageElement>((resolve, reject) => {
      const el = new Image();
      el.onload = () => resolve(el);
      el.onerror = () => reject(new Error("Image decode failed"));
      el.src = url;
    });

    const maxDim = 1800;
    const scale = Math.min(1, maxDim / Math.max(img.naturalWidth, img.naturalHeight));
    const w = Math.max(1, Math.round(img.naturalWidth * scale));
    const h = Math.max(1, Math.round(img.naturalHeight * scale));

    const canvas = document.createElement("canvas");
    canvas.width = w;
    canvas.height = h;
    const ctx = canvas.getContext("2d");
    if (!ctx) return file;

    // Preserve softer grayscale for Tamil diacritics; mild contrast boost for Latin screenshots
    ctx.filter = preserveGrayscaleOnly ? "grayscale(100%)" : "grayscale(100%) contrast(130%)";
    ctx.drawImage(img, 0, 0, w, h);

    const blob = await new Promise<Blob | null>((res) => canvas.toBlob(res, "image/png"));
    canvas.width = 0;
    canvas.height = 0;
    return blob || file;
  } finally {
    URL.revokeObjectURL(url);
  }
}

export async function terminateOcrWorker(): Promise<void> {
  if (activeWorker) {
    const w = activeWorker;
    activeWorker = null;
    try {
      await w.terminate();
    } catch {
      // ignore termination errors
    }
  }
}

export async function runLocalOcr(
  file: File,
  signal?: AbortSignal,
  onProgress?: (status: string) => void,
  ocrLang: OcrLanguage = "eng"
): Promise<OcrExtractionResult> {
  const t0 = performance.now();
  if (signal?.aborted) {
    throw new DOMException("Aborted", "AbortError");
  }

  onProgress?.("Preparing screenshot for local OCR...");
  const processedBlob = await preprocessImageToBlob(file, ocrLang.includes("tam"));

  if (signal?.aborted) {
    throw new DOMException("Aborted", "AbortError");
  }

  onProgress?.(`Running offline Tesseract.js worker (${ocrLang})...`);
  const { createWorker } = await import("tesseract.js");
  const worker = await createWorker(ocrLang, 1, {
    workerPath: "/ocr/worker.min.js",
    corePath: "/ocr",
    langPath: "/ocr",
    cacheMethod: "none",
    gzip: true,
  });
  activeWorker = worker;

  const onAbort = () => {
    void terminateOcrWorker();
  };
  signal?.addEventListener("abort", onAbort, { once: true });

  try {
    const { data } = await worker.recognize(processedBlob);
    if (signal?.aborted) {
      throw new DOMException("Aborted", "AbortError");
    }
    const text = (data.text || "").trim();
    const confidence = Math.round(data.confidence || 0);
    const lowConfidenceWarning =
      confidence < 65 || text.length === 0
        ? `OCR confidence is low (${confidence}%). Review and correct any misread text before analyzing.`
        : null;

    return {
      text,
      confidence,
      lowConfidenceWarning,
      durationMs: Math.round(performance.now() - t0),
    };
  } finally {
    signal?.removeEventListener("abort", onAbort);
    await terminateOcrWorker();
  }
}
