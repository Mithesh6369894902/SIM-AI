import { AlertTriangle, Download, Send, X } from "lucide-react";
import { stripImageMetadataOnDemand, type ExtractedAttachmentItem } from "./documentExtractor";

interface ShieldExtractionReviewProps {
  items: ExtractedAttachmentItem[];
  onUpdateText: (attachmentId: string, text: string) => void;
  onAnalyzeReviewed: () => void;
  onDiscard: () => void;
  isProcessing: boolean;
}

export function ShieldExtractionReview({
  items,
  onUpdateText,
  onAnalyzeReviewed,
  onDiscard,
  isProcessing,
}: ShieldExtractionReviewProps) {
  if (items.length === 0) return null;

  const hasAnyText = items.some((i) => i.extractedText.trim().length > 0);

  return (
    <div
      data-testid="shield-extraction-review"
      className="rounded-2xl border border-[var(--border)] bg-[var(--surface)] p-4 sm:p-5 space-y-4"
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <div className="text-[11px] font-semibold uppercase tracking-wider text-[#6D28D9] dark:text-[#A78BFA]">
            Review Extracted Text Before Analysis
          </div>
          <p className="text-xs text-[var(--text-secondary)]">
            Correct any OCR mistakes or add speaker labels (e.g., <code className="font-mono">Me:</code> / <code className="font-mono">Sender:</code>). Original files are never stored.
          </p>
        </div>
        <button
          type="button"
          onClick={onDiscard}
          className="inline-flex items-center gap-1 text-xs text-[var(--text-muted)] hover:text-[#C62828]"
        >
          <X className="w-3.5 h-3.5" />
          <span>Discard</span>
        </button>
      </div>

      <div className="space-y-3">
        {items.map((item, idx) => (
          <div
            key={item.attachmentId}
            className="p-3 rounded-xl bg-[var(--background-secondary)] border border-[var(--border)] space-y-2"
          >
            <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
              <span className="font-semibold text-[var(--text-primary)]">
                #{idx + 1} {item.name}
                {item.confidence !== undefined ? ` · OCR ${item.confidence}%` : ""}
                {item.pageCount !== undefined ? ` · ${item.pageCount} page(s)` : ""}
              </span>
              {item.sourceFile && item.metadataWarnings.length > 0 && (
                <button
                  type="button"
                  onClick={async () => {
                    if (!item.sourceFile) return;
                    const dataUrl = await stripImageMetadataOnDemand(item.sourceFile);
                    if (!dataUrl) return;
                    const a = document.createElement("a");
                    a.href = dataUrl;
                    a.download = `clean-${item.name}`;
                    a.click();
                  }}
                  className="inline-flex items-center gap-1 text-[11px] text-[#6D28D9] dark:text-[#A78BFA] hover:underline"
                >
                  <Download className="w-3 h-3" />
                  <span>Download metadata-free copy</span>
                </button>
              )}
            </div>

            {item.metadataWarnings.length > 0 && (
              <div className="p-2 rounded-lg bg-[#B45309]/10 border border-[#B45309]/25 text-[11px] text-[#B45309] dark:text-[#F59E0B] space-y-0.5">
                {item.metadataWarnings.map((w, i) => (
                  <div key={i} className="flex items-center gap-1.5">
                    <AlertTriangle className="w-3 h-3 shrink-0" />
                    <span>{w}</span>
                  </div>
                ))}
              </div>
            )}

            {item.warnings.map((w, i) => (
              <div key={i} className="text-[11px] text-[#B45309] dark:text-[#F59E0B]">
                • {w}
              </div>
            ))}

            <textarea
              data-testid={`shield-extracted-text-${idx}`}
              rows={4}
              value={item.extractedText}
              onChange={(e) => onUpdateText(item.attachmentId, e.target.value)}
              placeholder="No text extracted. You can type or paste what appeared in this attachment..."
              className="w-full rounded-lg p-2.5 text-xs bg-[var(--surface)] border border-[var(--border)] text-[var(--text-primary)] focus:outline-none focus:border-[#8B5CF6]"
            />
          </div>
        ))}
      </div>

      <div className="flex justify-end">
        <button
          type="button"
          data-testid="shield-analyze-extracted-button"
          disabled={!hasAnyText || isProcessing}
          onClick={onAnalyzeReviewed}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-[#6D28D9] hover:bg-[#5B21B6] disabled:opacity-45 text-white text-xs font-medium transition-colors"
        >
          <Send className="w-3.5 h-3.5" />
          <span>Mask PII & Analyze Safety</span>
        </button>
      </div>
    </div>
  );
}
