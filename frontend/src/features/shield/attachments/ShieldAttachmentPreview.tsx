import { ArrowDown, ArrowUp, FileText, Image as ImageIcon, Trash2 } from "lucide-react";
import type { ValidatedAttachment } from "./attachmentValidator";

interface ShieldAttachmentPreviewProps {
  attachments: ValidatedAttachment[];
  disabled: boolean;
  onMove: (index: number, delta: -1 | 1) => void;
  onRemove: (id: string) => void;
  onClearAll: () => void;
}

export function ShieldAttachmentPreview({
  attachments,
  disabled,
  onMove,
  onRemove,
  onClearAll,
}: ShieldAttachmentPreviewProps) {
  if (attachments.length === 0) return null;

  return (
    <div data-testid="shield-attachment-list" className="space-y-2">
      <div className="flex items-center justify-between text-[11px] text-[var(--text-secondary)]">
        <span>
          Attachments ({attachments.length}/5) — order reflects chronological sequence
        </span>
        <button
          type="button"
          disabled={disabled}
          onClick={onClearAll}
          className="text-[#C62828] dark:text-[#F87171] hover:underline disabled:opacity-40"
        >
          Clear all attachments
        </button>
      </div>

      <div className="space-y-1.5">
        {attachments.map((att, idx) => (
          <div
            key={att.id}
            data-testid={`shield-attachment-item-${idx}`}
            className="flex items-center justify-between gap-2 p-2 rounded-xl bg-[var(--background-secondary)] border border-[var(--border)] text-xs"
          >
            <div className="flex items-center gap-2.5 min-w-0">
              {att.previewUrl ? (
                <img
                  src={att.previewUrl}
                  alt={att.name}
                  className="w-9 h-9 rounded-lg object-cover border border-[var(--border)] shrink-0"
                />
              ) : (
                <div className="w-9 h-9 rounded-lg bg-[var(--surface)] border border-[var(--border)] flex items-center justify-center shrink-0">
                  {att.kind === "image" ? (
                    <ImageIcon className="w-4 h-4 text-[#6D28D9] dark:text-[#A78BFA]" />
                  ) : (
                    <FileText className="w-4 h-4 text-[#6D28D9] dark:text-[#A78BFA]" />
                  )}
                </div>
              )}

              <div className="min-w-0">
                <div className="flex items-center gap-1.5">
                  <span className="font-medium text-[var(--text-primary)] truncate max-w-[200px]">
                    {att.name}
                  </span>
                  <span className="px-1.5 py-0.5 rounded bg-[var(--surface)] border border-[var(--border)] text-[10px] uppercase text-[var(--text-muted)]">
                    {att.kind}
                  </span>
                  {att.isDuplicate && (
                    <span className="px-1.5 py-0.5 rounded bg-[#B45309]/10 text-[#B45309] dark:text-[#F59E0B] text-[10px]">
                      Duplicate
                    </span>
                  )}
                </div>
                <div className="text-[11px] text-[var(--text-muted)]">
                  {Math.max(1, Math.round(att.sizeBytes / 1024))} KB
                  {att.width && att.height ? ` · ${att.width}×${att.height}` : ""}
                </div>
              </div>
            </div>

            <div className="flex items-center gap-1 shrink-0">
              <button
                type="button"
                disabled={disabled || idx === 0}
                onClick={() => onMove(idx, -1)}
                aria-label="Move attachment up"
                className="p-1 rounded hover:bg-slate-200 dark:hover:bg-[#152238] disabled:opacity-30"
              >
                <ArrowUp className="w-3.5 h-3.5" />
              </button>
              <button
                type="button"
                disabled={disabled || idx === attachments.length - 1}
                onClick={() => onMove(idx, 1)}
                aria-label="Move attachment down"
                className="p-1 rounded hover:bg-slate-200 dark:hover:bg-[#152238] disabled:opacity-30"
              >
                <ArrowDown className="w-3.5 h-3.5" />
              </button>
              <button
                type="button"
                data-testid={`shield-remove-attachment-${idx}`}
                disabled={disabled}
                onClick={() => onRemove(att.id)}
                aria-label="Remove attachment"
                className="p-1 rounded text-slate-400 hover:text-[#F87171] disabled:opacity-30"
              >
                <Trash2 className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
