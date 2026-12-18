import type { ValidatedAttachment } from "./attachmentValidator";
import { terminateOcrWorker } from "./localOcr";

export function revokeAttachmentPreviews(attachments: ValidatedAttachment[]): void {
  for (const att of attachments) {
    if (att.previewUrl) {
      URL.revokeObjectURL(att.previewUrl);
    }
  }
}

export async function cleanupAllAttachmentState(attachments: ValidatedAttachment[]): Promise<void> {
  revokeAttachmentPreviews(attachments);
  await terminateOcrWorker();
}
