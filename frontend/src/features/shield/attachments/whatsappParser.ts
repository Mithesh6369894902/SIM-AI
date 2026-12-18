/**
 * Local WhatsApp plain-text export parser.
 * Anonymizes speaker names to Participant A, Participant B, ... in ephemeral memory.
 */

export interface WhatsAppParseResult {
  isWhatsAppExport: boolean;
  anonymizedText: string;
  participantCount: number;
  messageCount: number;
  mediaOmittedCount: number;
  warning: string | null;
}

const WA_LINE_RE =
  /^(?:\[?\d{1,2}[\/.-]\d{1,2}[\/.-]\d{2,4},?\s+\d{1,2}:\d{2}(?::\d{2})?(?:\s?[APap][Mm])?\]?\s*[-–]?\s*)([^:]{1,40}):\s+(.*)$/;
const WA_SYSTEM_RE =
  /^(?:\[?\d{1,2}[\/.-]\d{1,2}[\/.-]\d{2,4},?\s+\d{1,2}:\d{2}(?::\d{2})?(?:\s?[APap][Mm])?\]?\s*[-–]?\s*)(.*)$/;

export function parseWhatsAppExport(rawText: string, selfParticipantLabel?: string): WhatsAppParseResult {
  const lines = rawText.replace(/\r\n/g, "\n").split("\n");
  const speakerMap = new Map<string, string>();
  const labels = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";

  const getAlias = (speaker: string): string => {
    const existing = speakerMap.get(speaker);
    if (existing) return existing;
    const idx = speakerMap.size;
    const alias = `Participant ${labels[idx] || idx + 1}`;
    speakerMap.set(speaker, alias);
    return alias;
  };

  const outLines: string[] = [];
  let matchedMsgs = 0;
  let mediaOmittedCount = 0;
  let lastAlias: string | null = null;

  for (const rawLine of lines) {
    const line = rawLine.trim();
    if (!line) continue;

    const m = WA_LINE_RE.exec(line);
    if (m) {
      matchedMsgs += 1;
      const rawSpeaker = m[1].trim();
      const body = m[2].trim();
      let alias = getAlias(rawSpeaker);
      if (selfParticipantLabel && alias === selfParticipantLabel) {
        alias = "Me";
      }
      lastAlias = alias;

      if (/<media omitted>|image omitted|video omitted|audio omitted/i.test(body)) {
        mediaOmittedCount += 1;
        outLines.push(`${alias}: [Media omitted in export]`);
      } else {
        outLines.push(`${alias}: ${body}`);
      }
      continue;
    }

    if (WA_SYSTEM_RE.test(line)) {
      // System notification line (e.g., encryption notice, group change) -> skip
      continue;
    }

    // Multiline continuation
    if (lastAlias) {
      outLines.push(`${lastAlias}: ${line}`);
    } else {
      outLines.push(line);
    }
  }

  const isWhatsAppExport = matchedMsgs >= 2;
  return {
    isWhatsAppExport,
    anonymizedText: isWhatsAppExport ? outLines.join("\n") : rawText,
    participantCount: speakerMap.size,
    messageCount: matchedMsgs,
    mediaOmittedCount,
    warning: isWhatsAppExport
      ? mediaOmittedCount > 0
        ? `Parsed ${matchedMsgs} WhatsApp messages (${speakerMap.size} anonymized participants). ${mediaOmittedCount} omitted media placeholder(s) were not reconstructed.`
        : `Parsed ${matchedMsgs} WhatsApp messages (${speakerMap.size} anonymized participants).`
      : null,
  };
}
