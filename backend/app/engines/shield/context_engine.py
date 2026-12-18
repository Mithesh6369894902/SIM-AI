"""Builds minimized chronological ParsedMessage context using Phase 3 privacy masking."""

from app.engines.shield.conversation_parser import parse_raw_lines
from app.engines.shield.types import ParsedMessage
from app.engines.shield_privacy import analyze_and_mask_text


def build_conversation_context(raw_text: str) -> tuple[list[ParsedMessage], dict]:
    """
    Parse and minimize each message chronologically.
    Returns (parsed_messages, privacy_summary).
    """
    privacy_summary = analyze_and_mask_text(raw_text, include_masked_text=True)
    masked_full = privacy_summary.get("masked_text") or ""
    raw_records = parse_raw_lines(raw_text)
    masked_lines = masked_full.splitlines()

    parsed: list[ParsedMessage] = []
    # Map line number -> privacy categories from Phase 3 findings
    line_cats: dict[int, list[str]] = {}
    for f in privacy_summary.get("findings", []):
        for ln in f.get("line_numbers", []):
            line_cats.setdefault(ln, []).append(f["category"])

    for rec in raw_records:
        idx = rec["index"]
        m_text = masked_lines[idx - 1] if (idx - 1) < len(masked_lines) else rec["body"]
        # Strip speaker prefix from masked text if speaker was parsed
        if rec["speaker"] and ":" in m_text:
            _, after = m_text.split(":", 1)
            m_text = after.strip()

        parsed.append(
            ParsedMessage(
                index=idx,
                speaker=rec["speaker"],
                speaker_uncertain=rec["speaker_uncertain"],
                minimized_text=m_text,
                normalized_lower=m_text.lower(),
                is_quoted=rec["is_quoted"],
                is_historical_or_hypothetical=rec["is_historical_or_hypothetical"],
                has_refusal=rec["has_refusal"],
                privacy_categories=sorted(set(line_cats.get(idx, []))),
            )
        )

    del raw_records
    return parsed, privacy_summary
