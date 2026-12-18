"""Personal Knowledge Delta Engine: compares incoming content against historical memory."""

import re
from dataclasses import dataclass


STOPWORDS = {
    "the", "and", "for", "that", "this", "with", "from", "your", "you", "are", "was",
    "were", "have", "has", "had", "not", "but", "can", "will", "just", "about", "into",
    "what", "when", "where", "which", "how", "why", "all", "any", "use", "using", "used",
    "more", "most", "some", "such", "than", "then", "them", "they", "their", "there",
    "here", "also", "only", "make", "made", "need", "want", "step", "steps", "post",
}

CONFLICT_PAIRS = (
    ("always", "never"),
    ("avoid", "use"),
    ("required", "optional"),
    ("must", "skip"),
    ("fast", "slow"),
    ("sync", "async"),
    ("monolith", "microservice"),
    ("sql", "nosql"),
    ("morning", "night"),
    ("fasting", "breakfast"),
)

UNSUPPORTED_MARKERS = (
    "guaranteed", "100%", "always works", "no downsides", "secret trick",
    "everyone should", "never fails", "instant results", "trust me",
)


@dataclass
class KnowledgeDeltaResult:
    extracted_concepts: list[str]
    repeated_concepts: list[str]
    new_concepts: list[str]
    complementary_info: list[str]
    conflicting_info: list[str]
    unsupported_assumptions: list[str]


def extract_concepts(text: str, max_concepts: int = 12) -> list[str]:
    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9_+-]{2,}", (text or "").lower())
    freq: dict[str, int] = {}
    for tok in tokens:
        if tok in STOPWORDS or tok.isdigit():
            continue
        freq[tok] = freq.get(tok, 0) + 1
    ranked = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))
    return [k for k, _ in ranked[:max_concepts]]


def analyze_knowledge_delta(
    incoming_text: str,
    historical_texts: list[tuple[str, str]],  # [(title, text), ...]
) -> KnowledgeDeltaResult:
    """Compare incoming text with retrieved historical memory."""
    incoming_concepts = extract_concepts(incoming_text, max_concepts=14)
    historical_concepts: set[str] = set()
    for title, htext in historical_texts:
        historical_concepts.update(extract_concepts(f"{title} {htext}", max_concepts=20))

    repeated = [c for c in incoming_concepts if c in historical_concepts]
    new = [c for c in incoming_concepts if c not in historical_concepts]

    complementary: list[str] = []
    if repeated and new:
        complementary.append(
            f"Connects familiar topics ({', '.join(repeated[:3])}) with new concepts ({', '.join(new[:4])})."
        )

    conflicting: list[str] = []
    inc_lower = (incoming_text or "").lower()
    for title, htext in historical_texts:
        h_lower = htext.lower()
        for a, b in CONFLICT_PAIRS:
            if (a in inc_lower and b in h_lower) or (b in inc_lower and a in h_lower):
                conflicting.append(
                    f"Potential tension with '{title}': '{a}' vs '{b}' framing."
                )
                break

    unsupported: list[str] = []
    for marker in UNSUPPORTED_MARKERS:
        if marker in inc_lower:
            unsupported.append(f"Contains strong unqualified claim ('{marker}') without cited evidence.")

    return KnowledgeDeltaResult(
        extracted_concepts=incoming_concepts,
        repeated_concepts=repeated,
        new_concepts=new,
        complementary_info=complementary,
        conflicting_info=conflicting[:5],
        unsupported_assumptions=unsupported[:5],
    )
