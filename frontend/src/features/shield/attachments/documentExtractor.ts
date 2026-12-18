import type { ValidatedAttachment } from "./attachmentValidator";
import { runLocalOcr, type OcrLanguage } from "./localOcr";
import { parseWhatsAppExport } from "./whatsappParser";
import { API_ORIGIN } from "../../../config/env";

export interface ExtractedAttachmentItem {
  attachmentId: string;
  name: string;
  kind: ValidatedAttachment["kind"];
  extractedText: string;
  confidence?: number;
  warnings: string[];
  metadataWarnings: string[];
  sourceFile?: File;
  pageCount?: number;
  isDuplicate: boolean;
}

export async function stripImageMetadataOnDemand(file: File): Promise<string | null> {
  const token = await getShieldToken();
  const fd = new FormData();
  fd.append("file", file);
  fd.append("strip_metadata", "true");
  const res = await fetch(`${API_ORIGIN}/api/shield/inspect-image`, {
    method: "POST",
    cache: "no-store",
    headers: { "X-Shield": token },
    body: fd,
  });
  if (!res.ok) return null;
  const data = (await res.json()) as { cleaned_image_data_url: string | null };
  return data.cleaned_image_data_url;
}

async function getShieldToken(signal?: AbortSignal): Promise<string> {
  const res = await fetch(`${API_ORIGIN}/api/shield/token`, { cache: "no-store", signal });
  if (!res.ok) throw new Error("Unable to initialize private session token.");
  const data = (await res.json()) as { token: string };
  return data.token;
}

export async function extractAttachmentContent(
  att: ValidatedAttachment,
  signal?: AbortSignal,
  onStage?: (stage: string) => void,
  ocrLang: OcrLanguage = "eng"
): Promise<ExtractedAttachmentItem> {
  if (att.kind === "text") {
    onStage?.("Reading text attachment...");
    const raw = await att.file.text();
    const wa = parseWhatsAppExport(raw);
    return {
      attachmentId: att.id,
      name: att.name,
      kind: "text",
      extractedText: wa.anonymizedText,
      warnings: wa.warning ? [wa.warning] : [],
      metadataWarnings: [],
      isDuplicate: att.isDuplicate,
    };
  }

  if (att.kind === "pdf") {
    onStage?.("Extracting PDF text locally...");
    const token = await getShieldToken(signal);
    const fd = new FormData();
    fd.append("file", att.file);
    const res = await fetch(`${API_ORIGIN}/api/shield/extract-pdf`, {
      method: "POST",
      cache: "no-store",
      headers: { "X-Shield": token },
      body: fd,
      signal,
    });
    if (!res.ok) {
      let msg = "PDF extraction failed.";
      try {
        const err = await res.json();
        if (err?.detail) msg = String(err.detail);
      } catch {
        // ignore
      }
      throw new Error(msg);
    }
    const data = (await res.json()) as {
      page_count: number;
      extracted_text: string;
      is_scanned_or_empty: boolean;
      truncated: boolean;
      limitation: string;
    };
    const warnings: string[] = [data.limitation];
    if (data.truncated) warnings.push("Extracted text was bounded to 20,000 characters.");
    return {
      attachmentId: att.id,
      name: att.name,
      kind: "pdf",
      extractedText: data.extracted_text,
      warnings,
      metadataWarnings: [],
      pageCount: data.page_count,
      isDuplicate: att.isDuplicate,
    };
  }

  // Image: inspect metadata categories only (strip only on explicit user download request)
  onStage?.("Checking image metadata...");
  const token = await getShieldToken(signal);
  const fd = new FormData();
  fd.append("file", att.file);
  fd.append("strip_metadata", "false");
  let metadataWarnings: string[] = [];
  try {
    const metaRes = await fetch(`${API_ORIGIN}/api/shield/inspect-image`, {
      method: "POST",
      cache: "no-store",
      headers: { "X-Shield": token },
      body: fd,
      signal,
    });
    if (metaRes.ok) {
      const m = (await metaRes.json()) as {
        metadata_warnings: string[];
      };
      metadataWarnings = m.metadata_warnings || [];
    }
  } catch (err) {
    if ((err as Error).name === "AbortError") throw err;
  }

  onStage?.("Extracting text from screenshot (offline OCR)...");
  const ocr = await runLocalOcr(att.file, signal, onStage, ocrLang);
  const warnings: string[] = [];
  if (ocrLang.includes("tam")) {
    warnings.push(
      "Tamil/mixed-script OCR accuracy is limited on screenshots; please review and manually correct or type Tamil text below before analyzing."
    );
  }
  if (ocr.lowConfidenceWarning) warnings.push(ocr.lowConfidenceWarning);
  if (att.isDuplicate) warnings.push("This screenshot matches an earlier attachment.");

  return {
    attachmentId: att.id,
    name: att.name,
    kind: "image",
    extractedText: ocr.text,
    confidence: ocr.confidence,
    warnings,
    metadataWarnings,
    sourceFile: att.file,
    isDuplicate: att.isDuplicate,
  };
}
