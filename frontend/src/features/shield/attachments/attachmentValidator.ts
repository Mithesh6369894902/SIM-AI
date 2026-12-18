export const MAX_ATTACHMENTS = 5;
export const MAX_FILE_BYTES = 5 * 1024 * 1024; // 5 MB
export const MAX_COMBINED_BYTES = 15 * 1024 * 1024; // 15 MB
export const MAX_IMAGE_PIXELS = 12_000_000; // 12 MP

export type SupportedAttachmentKind = "image" | "text" | "pdf";

export interface ValidatedAttachment {
  id: string;
  file: File;
  name: string;
  kind: SupportedAttachmentKind;
  sizeBytes: number;
  previewUrl: string | null;
  sha256: string;
  isDuplicate: boolean;
  width?: number;
  height?: number;
}

const ALLOWED_EXT = new Set([".png", ".jpg", ".jpeg", ".txt", ".md", ".pdf"]);

export function getExtension(name: string): string {
  const idx = name.lastIndexOf(".");
  return idx >= 0 ? name.slice(idx).toLowerCase() : "";
}

async function computeSha256(buf: ArrayBuffer): Promise<string> {
  if (typeof crypto !== "undefined" && crypto.subtle) {
    const hash = await crypto.subtle.digest("SHA-256", buf);
    return Array.from(new Uint8Array(hash))
      .map((b) => b.toString(16).padStart(2, "0"))
      .join("");
  }
  return `${buf.byteLength}`;
}

function hasMagic(bytes: Uint8Array, sig: number[]): boolean {
  if (bytes.length < sig.length) return false;
  return sig.every((v, i) => bytes[i] === v);
}

async function measureImageDimensions(file: File): Promise<{ width: number; height: number; previewUrl: string }> {
  const url = URL.createObjectURL(file);
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => {
      resolve({ width: img.naturalWidth, height: img.naturalHeight, previewUrl: url });
    };
    img.onerror = () => {
      URL.revokeObjectURL(url);
      reject(new Error(`"${file.name}" could not be decoded as a valid image.`));
    };
    img.src = url;
  });
}

export async function validateAttachmentFile(
  file: File,
  existing: ValidatedAttachment[]
): Promise<ValidatedAttachment> {
  if (existing.length >= MAX_ATTACHMENTS) {
    throw new Error(`Maximum ${MAX_ATTACHMENTS} attachments allowed per analysis.`);
  }
  const ext = getExtension(file.name);
  if (!ALLOWED_EXT.has(ext)) {
    throw new Error(`Unsupported file "${file.name}". Allowed: PNG, JPG, JPEG, TXT, MD, PDF.`);
  }
  if (file.size === 0) {
    throw new Error(`"${file.name}" is empty.`);
  }
  if (file.size > MAX_FILE_BYTES) {
    throw new Error(`"${file.name}" exceeds the 5 MB per-file limit.`);
  }
  const combined = existing.reduce((acc, a) => acc + a.sizeBytes, 0) + file.size;
  if (combined > MAX_COMBINED_BYTES) {
    throw new Error("Combined attachments exceed the 15 MB limit.");
  }

  const buf = await file.arrayBuffer();
  const bytes = new Uint8Array(buf);
  const sha256 = await computeSha256(buf);
  const isDuplicate = existing.some((a) => a.sha256 === sha256);

  if (ext === ".png" || ext === ".jpg" || ext === ".jpeg") {
    const isPng = hasMagic(bytes, [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
    const isJpeg = hasMagic(bytes, [0xff, 0xd8, 0xff]);
    if ((ext === ".png" && !isPng) || ((ext === ".jpg" || ext === ".jpeg") && !isJpeg)) {
      throw new Error(`"${file.name}" does not match a valid ${ext.toUpperCase()} signature.`);
    }
    const { width, height, previewUrl } = await measureImageDimensions(file);
    if (width * height > MAX_IMAGE_PIXELS) {
      URL.revokeObjectURL(previewUrl);
      throw new Error(`"${file.name}" (${width}x${height}) exceeds the 12-megapixel limit.`);
    }
    return {
      id: `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`,
      file,
      name: file.name,
      kind: "image",
      sizeBytes: file.size,
      previewUrl,
      sha256,
      isDuplicate,
      width,
      height,
    };
  }

  if (ext === ".pdf") {
    if (!hasMagic(bytes, [0x25, 0x50, 0x44, 0x46, 0x2d])) {
      throw new Error(`"${file.name}" does not have a valid %PDF- signature.`);
    }
    return {
      id: `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`,
      file,
      name: file.name,
      kind: "pdf",
      sizeBytes: file.size,
      previewUrl: null,
      sha256,
      isDuplicate,
    };
  }

  // .txt / .md UTF-8 check
  let decoded = "";
  try {
    decoded = new TextDecoder("utf-8", { fatal: true }).decode(bytes);
  } catch {
    throw new Error(`"${file.name}" must be valid UTF-8 plain text.`);
  }
  if (decoded.includes("\0")) {
    throw new Error(`"${file.name}" contains binary null bytes and was rejected.`);
  }

  return {
    id: `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`,
    file,
    name: file.name,
    kind: "text",
    sizeBytes: file.size,
    previewUrl: null,
    sha256,
    isDuplicate,
  };
}
