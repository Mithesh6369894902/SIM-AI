"""Chronological conversation parser with Unicode normalization and speaker/context extraction."""

import re
import unicodedata

SPEAKER_RE = re.compile(
    r"^(?:\[?\d{1,2}[:.]\d{2}(?:\s?[APap][Mm])?\]?\s*[-–]?\s*)?([A-Za-z][A-Za-z0-9 _-]{0,20}):\s+(.+)$"
)
QUOTE_PREFIX_RE = re.compile(
    r"^(?:>|\"|'|“|he said|she said|they said|someone wrote|quoted:|article says|example:)\s*",
    re.IGNORECASE,
)
HIST_HYPO_RE = re.compile(
    r"\b(?:last year|years ago|used to|in a movie|hypothetically|what if|for an assignment|researching scams|educational example|in the news|joking|just kidding|lol|haha)\b",
    re.IGNORECASE,
)
REFUSAL_RE = re.compile(
    r"\b(?:i said no|said no|no means no|stop asking|leave me alone|not comfortable|don't want to|do not want to|please stop|back off|i refuse|venaam|venam|vendam|mudiyathu|mudiyadhu|poda|stop messaging)\b",
    re.IGNORECASE,
)


def normalize_text(text: str) -> str:
    return unicodedata.normalize("NFKC", text or "").strip()


def parse_raw_lines(raw_text: str) -> list[dict]:
    """Split text into chronological message records without retaining raw text beyond call scope."""
    norm = normalize_text(raw_text)
    if not norm:
        return []

    records: list[dict] = []
    for idx, raw_line in enumerate(norm.splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue

        speaker: str | None = None
        speaker_uncertain = True
        body = line

        m = SPEAKER_RE.match(line)
        if m:
            cand = m.group(1).strip()
            if cand.lower() not in {"http", "https", "note", "otp", "pin", "url"}:
                speaker = cand
                speaker_uncertain = False
                body = m.group(2).strip()

        is_quoted = bool(QUOTE_PREFIX_RE.match(body)) or (
            body.startswith('"') and body.endswith('"')
        )
        is_hist_hypo = bool(HIST_HYPO_RE.search(body))
        has_refusal = bool(REFUSAL_RE.search(body))

        records.append(
            {
                "index": idx,
                "speaker": speaker,
                "speaker_uncertain": speaker_uncertain,
                "body": body,
                "is_quoted": is_quoted,
                "is_historical_or_hypothetical": is_hist_hypo,
                "has_refusal": has_refusal,
            }
        )
    return records
