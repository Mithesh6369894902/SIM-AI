import { useRef, useState } from "react";
import { AlertCircle, Paperclip, Send, Square } from "lucide-react";
import type { ValidatedAttachment } from "../attachments/attachmentValidator";
import { ShieldAttachmentPreview } from "../attachments/ShieldAttachmentPreview";

interface ShieldComposerProps {
  draftInput: string;
  attachments: ValidatedAttachment[];
  extractionStage: string | null;
  onChangeDraft: (val: string) => void;
  onAddAttachments: (files: FileList | File[]) => void;
  onMoveAttachment: (index: number, delta: -1 | 1) => void;
  onRemoveAttachment: (id: string) => void;
  onClearAttachments: () => void;
  onSubmit: () => void;
  onCancel: () => void;
  isProcessing: boolean;
  backendAvailable: boolean;
  errorMessage: string | null;
}

export function ShieldComposer({
  draftInput,
  attachments,
  extractionStage,
  onChangeDraft,
  onAddAttachments,
  onMoveAttachment,
  onRemoveAttachment,
  onClearAttachments,
  onSubmit,
  onCancel,
  isProcessing,
  backendAvailable,
  errorMessage,
}: ShieldComposerProps) {
  const fileRef = useRef<HTMLInputElement | null>(null);
  const [dragOver, setDragOver] = useState(false);

  const canSubmit = backendAvailable && !isProcessing && (draftInput.trim().length > 0 || attachments.length > 0);

  return (
    <div
      onDragOver={(e) => {
        e.preventDefault();
        setDragOver(true);
      }}
      onDragLeave={() => setDragOver(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragOver(false);
        if (e.dataTransfer.files?.length) {
          onAddAttachments(e.dataTransfer.files);
        }
      }}
      className={`rounded-2xl border bg-[var(--surface)] p-4 sm:p-5 space-y-3 shadow-[0_2px_12px_rgba(28,25,37,0.04)] dark:shadow-none transition-colors ${
        dragOver
          ? "border-[#6D28D9] bg-[var(--lavender-muted)]"
          : "border-[var(--border)]"
      }`}
    >
      {!backendAvailable && (
        <div
          role="status"
          data-testid="shield-backend-notice"
          className="flex items-start gap-2.5 p-3 rounded-xl bg-[#B45309]/10 border border-[#B45309]/25 text-[#B45309] dark:text-[#F59E0B] text-xs leading-relaxed"
        >
          <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
          <span>
            Private Shield endpoint is currently unreachable. Submission is disabled (fail-closed) and will never fall back to standard mode.
          </span>
        </div>
      )}

      {errorMessage && (
        <div
          role="alert"
          data-testid="shield-error-alert"
          className="p-3 rounded-xl bg-[#C62828]/10 border border-[#C62828]/25 text-[#C62828] dark:text-[#F87171] text-xs"
        >
          {errorMessage}
        </div>
      )}

      {extractionStage && (
        <div
          data-testid="shield-processing-stage"
          className="px-3 py-2 rounded-xl bg-[var(--lavender-muted)] border border-[var(--border)] text-[#5B21B6] dark:text-[#C4B5FD] text-xs font-medium"
        >
          {extractionStage}
        </div>
      )}

      <label htmlFor="shield-input" className="block text-xs font-medium text-[var(--text-primary)]">
        Paste messages or attach screenshots / documents (PNG, JPG, TXT, MD, PDF · max 5 files / 5MB each)
      </label>

      <ShieldAttachmentPreview
        attachments={attachments}
        disabled={isProcessing}
        onMove={onMoveAttachment}
        onRemove={onRemoveAttachment}
        onClearAll={onClearAttachments}
      />

      <textarea
        id="shield-input"
        data-testid="shield-composer-input"
        rows={4}
        maxLength={20000}
        value={draftInput}
        onChange={(e) => onChangeDraft(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            if (canSubmit) onSubmit();
          }
        }}
        disabled={!backendAvailable || isProcessing}
        autoComplete="off"
        spellCheck={false}
        placeholder="Paste text in chronological order, or drop screenshots / WhatsApp .txt / PDFs here..."
        className="w-full resize-y rounded-xl px-3.5 py-2.5 text-sm bg-[var(--background-secondary)] border border-[var(--border)] text-[var(--text-primary)] placeholder:text-[var(--text-muted)] disabled:opacity-60 disabled:cursor-not-allowed focus:outline-none focus:border-[#8B5CF6]"
      />

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <input
            ref={fileRef}
            data-testid="shield-file-input"
            type="file"
            multiple
            accept=".png,.jpg,.jpeg,.txt,.md,.pdf"
            onChange={(e) => {
              if (e.target.files?.length) onAddAttachments(e.target.files);
              if (fileRef.current) fileRef.current.value = "";
            }}
            className="hidden"
          />
          <button
            type="button"
            data-testid="shield-attach-button"
            disabled={!backendAvailable || isProcessing}
            onClick={() => fileRef.current?.click()}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[var(--background-secondary)] hover:bg-[var(--surface-hover)] border border-[var(--border)] text-xs font-medium text-[var(--text-primary)] disabled:opacity-40 transition-colors"
          >
            <Paperclip className="w-3.5 h-3.5 text-[#6D28D9] dark:text-[#A78BFA]" />
            <span>Attach Screenshot / File</span>
          </button>
        </div>

        {isProcessing ? (
          <button
            type="button"
            data-testid="shield-cancel-button"
            onClick={onCancel}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-[#C62828] text-white text-xs font-medium hover:opacity-90"
          >
            <Square className="w-3.5 h-3.5 fill-current" />
            <span>Stop &amp; Clear</span>
          </button>
        ) : (
          <button
            type="button"
            data-testid="shield-submit-button"
            disabled={!canSubmit}
            onClick={onSubmit}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-[#6D28D9] hover:bg-[#5B21B6] active:bg-[#4C1D95] disabled:opacity-40 disabled:cursor-not-allowed text-white text-xs font-medium transition-colors"
          >
            <Send className="w-3.5 h-3.5" />
            <span>{attachments.length > 0 ? "Extract & Review" : "Run Safety Check"}</span>
          </button>
        )}
      </div>
    </div>
  );
}
