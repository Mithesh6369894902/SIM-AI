"""Local deterministic PII & sensitive-information detection and masking engine for SIM Shield."""

import re
import time
from dataclasses import dataclass


@dataclass(frozen=True)
class PrivacyRule:
    category: str
    placeholder: str
    pattern: re.Pattern[str]
    note: str


PRIVACY_RULES: tuple[PrivacyRule, ...] = (
    PrivacyRule(
        category="credential",
        placeholder="[CREDENTIAL]",
        pattern=re.compile(
            r"(?i)\b(?:otp|pin|password|passcode|verification\s+code|login\s+code|secret\s+key)\s*(?:is|:|=)?\s*[a-z0-9@#\$%\^&\*\-_!]{4,24}\b"
            r"|\b(?:sk-[a-zA-Z0-9]{16,}|ghp_[a-zA-Z0-9]{20,})\b"
        ),
        note="Possible authentication credential, OTP, PIN, or secret token detected.",
    ),
    PrivacyRule(
        category="email",
        placeholder="[EMAIL]",
        pattern=re.compile(r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b"),
        note="Email address detected and masked.",
    ),
    PrivacyRule(
        category="phone",
        placeholder="[PHONE]",
        pattern=re.compile(
            r"(?<!\d)(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3,5}\)?[\s.-]?)?\d{3,5}[\s.-]?\d{4,5}(?!\d)"
        ),
        note="Possible phone or contact number detected and masked.",
    ),
    PrivacyRule(
        category="financial_data",
        placeholder="[FINANCIAL_DATA]",
        pattern=re.compile(
            r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b"  # Aadhaar-like 12-digit
            r"|\b[A-Z]{5}[0-9]{4}[A-Z]\b"  # PAN-like
            r"|\b[a-zA-Z0-9.\-_]{2,}@(?:upi|okaxis|okicici|oksbi|okhdfcbank|ybl|paytm|ibl)\b"
            r"|(?i:\b(?:bank\s+account|a/c|ifsc|cvv|card\s+number|routing)\s*(?:is|no\.?|:|=)?\s*[A-Z0-9\-]{4,20}\b)"
        ),
        note="Possible government ID (Aadhaar/PAN-like), UPI ID, or financial/banking reference detected.",
    ),
    PrivacyRule(
        category="identifier",
        placeholder="[IDENTIFIER]",
        pattern=re.compile(
            r"(?i)\b(?:student\s*id|employee\s*id|roll\s*no\.?|reg(?:istration)?\s*no\.?|id\s*number)\s*(?:is|:|=)?\s*[A-Z0-9\-]{3,20}\b"
        ),
        note="Possible student, employee, or institutional identifier detected.",
    ),
    PrivacyRule(
        category="sensitive_url",
        placeholder="[SENSITIVE_URL]",
        pattern=re.compile(
            r"https?://[^\s<>\"']+\?(?:[^\s<>\"']*(?:token|auth|key|email|phone|session|sig)=[^\s<>\"']+)"
        ),
        note="URL containing query parameters that may carry tokens or personal data masked.",
    ),
    PrivacyRule(
        category="address",
        placeholder="[ADDRESS]",
        pattern=re.compile(
            r"(?i:\b\d{1,5}\s+[a-z0-9\s]{2,30}\s+(?:street|st|road|rd|avenue|ave|lane|ln|nagar|colony|sector|block|apt|apartment|flat)\b)"
            r"|(?i:\b(?:pin\s*code|postal\s*code|zip\s*code)\s*(?:is|:|=)?\s*\d{5,6}\b)"
        ),
        note="Possible street or postal address detail detected.",
    ),
    PrivacyRule(
        category="location",
        placeholder="[LOCATION]",
        pattern=re.compile(
            r"(?i:\b(?:i\s+live\s+(?:at|in)|my\s+home\s+is\s+(?:at|in)|live\s+location|near\s+[a-z0-9\s]{2,25}|hostel|campus\s+gate|bus\s+stop|metro\s+station)\b)"
            r"|\b-?\d{1,2}\.\d{4,},\s*-?\d{1,3}\.\d{4,}\b"
        ),
        note="Location or routine-revealing landmark reference detected.",
    ),
    PrivacyRule(
        category="institution",
        placeholder="[INSTITUTION]",
        pattern=re.compile(
            r"(?i)\b(?:college|university|school|institute|office|company|work\s+at|studying\s+at)\s+[A-Z][a-zA-Z0-9\s&]{2,35}\b"
        ),
        note="Educational institution or workplace reference detected.",
    ),
    PrivacyRule(
        category="person",
        placeholder="[PERSON]",
        pattern=re.compile(
            r"(?i)\b(?:my\s+name\s+is|i\s+am|call\s+me)\s+([A-Z][a-z]{1,20}(?:\s+[A-Z][a-z]{1,20})?)\b"
        ),
        note="Possible personal name in self-introduction detected (heuristic).",
    ),
)

PRIVACY_LIMITATIONS: list[str] = [
    "Deterministic pattern matching can miss context-dependent names, slang, or non-standard formats.",
    "False positives may occur (e.g., 10-digit non-phone numbers masked as [PHONE]).",
    "Clearing removes application references only and cannot guarantee physical RAM, OS swap, clipboard, or browser extension erasure.",
]


def analyze_and_mask_text(raw_text: str, include_masked_text: bool = True) -> dict:
    """
    Detect and mask sensitive PII locally without persisting any raw or masked text.
    Uses try/finally to release intermediate references promptly.
    """
    t0 = time.perf_counter()
    working_lines: list[str] = []
    try:
        lines = raw_text.splitlines()
        counts: dict[str, int] = {}
        line_map: dict[str, list[int]] = {}
        placeholders: dict[str, str] = {}
        notes: dict[str, str] = {}

        for idx, line in enumerate(lines, start=1):
            masked_line = line
            for rule in PRIVACY_RULES:
                matches = list(rule.pattern.finditer(masked_line))
                if matches:
                    counts[rule.category] = counts.get(rule.category, 0) + len(matches)
                    line_map.setdefault(rule.category, []).append(idx)
                    placeholders[rule.category] = rule.placeholder
                    notes[rule.category] = rule.note
                    masked_line = rule.pattern.sub(rule.placeholder, masked_line)
            working_lines.append(masked_line)

        findings = [
            {
                "category": cat,
                "placeholder": placeholders[cat],
                "count": counts[cat],
                "line_numbers": line_map[cat][:10],
                "note": notes[cat],
            }
            for cat in counts
        ]

        elapsed_ms = round((time.perf_counter() - t0) * 1000, 3)
        return {
            "line_count": len(lines),
            "total_redactions": sum(counts.values()),
            "categories_detected": list(counts.keys()),
            "findings": findings,
            "masked_text": "\n".join(working_lines) if include_masked_text else None,
            "processing_ms": elapsed_ms,
            "limitations": PRIVACY_LIMITATIONS,
            "phase_notice": (
                "Phase 3 Privacy Analysis active: PII detection and masking completed locally with zero persistence. "
                "Full contextual safety & LLM reasoning will be enabled in Phases 4–5."
            ),
        }
    finally:
        working_lines.clear()
        del raw_text
