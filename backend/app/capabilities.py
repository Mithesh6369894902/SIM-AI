"""Registry and automatic router for all 15 SIM AI social media problem-solving capabilities."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CapabilitySpec:
    id: str
    number: int
    name: str
    short_description: str
    keywords: tuple[str, ...]
    suggested_prompt: str
    reasoning_focus: str


CAPABILITIES: tuple[CapabilitySpec, ...] = (
    CapabilitySpec(
        id="forgotten_saved_recovery",
        number=1,
        name="Forgotten Saved Content Recovery",
        short_description="Rediscover bookmarks and saved posts you forgot why you saved.",
        keywords=("forgot", "forgotten", "bookmark", "bookmarked", "why did i save", "recover saved"),
        suggested_prompt="Help me recover why I saved my past posts about FastAPI or study plans and link them to my current goals.",
        reasoning_focus="Retrieve older saved content, surface original user_purpose and linked intentions, and explain why it matters now.",
    ),
    CapabilitySpec(
        id="lost_content_retrieval",
        number=2,
        name="Lost Content Retrieval",
        short_description="Find a half-remembered post or tip using vague natural-language clues.",
        keywords=("find", "lost", "where was", "remember that post", "search", "locate", "which video"),
        suggested_prompt="I remember seeing a post about reducing Python memory usage or React state tips—find it in my saved memory.",
        reasoning_focus="Use semantic similarity search over episodic memory and cite exact saved titles, platforms, and URLs.",
    ),
    CapabilitySpec(
        id="repeated_info_detection",
        number=3,
        name="Repeated Information Detection",
        short_description="Spot redundant advice across feeds so you stop re-reading the same points.",
        keywords=("repeated", "duplicate", "same thing", "again", "already saw", "redundant", "repost"),
        suggested_prompt="Analyze this new post against my saved memory and tell me what is genuinely new versus repeated.",
        reasoning_focus="Run Personal Knowledge Delta comparison to separate repeated concepts from novel concepts.",
    ),
    CapabilitySpec(
        id="incomplete_tutorial_analysis",
        number=4,
        name="Incomplete Tutorial Analysis",
        short_description="Detect skipped prerequisites, missing steps, and broken sequences in guides.",
        keywords=("tutorial", "guide", "steps", "missing step", "incomplete", "how to", "setup", "skipped"),
        suggested_prompt="Check my saved deployment or coding tutorial for missing prerequisites, skipped steps, and unverified assumptions.",
        reasoning_focus="Extract procedural steps, flag missing prerequisites or gaps in Information Debt, and never invent missing facts.",
    ),
    CapabilitySpec(
        id="unanswered_comment_assistance",
        number=5,
        name="Unanswered Comment Assistance",
        short_description="Draft clear, grounded replies or resolve questions left unanswered in threads.",
        keywords=("comment", "reply", "unanswered", "thread", "respond", "question in comments"),
        suggested_prompt="Help me resolve an unanswered question from a comment thread using my saved knowledge.",
        reasoning_focus="Identify the core question, ground any answer strictly in retrieved memory or general principles, and flag uncertainty.",
    ),
    CapabilitySpec(
        id="unnecessary_scrolling_analysis",
        number=6,
        name="Unnecessary Scrolling Analysis",
        short_description="Audit feed consumption against your active intentions to cut aimless scrolling.",
        keywords=("scrolling", "doomscroll", "waste time", "feed", "distracted", "too much time", "focus"),
        suggested_prompt="Audit my saved content and active intentions to show where I am consuming without progressing.",
        reasoning_focus="Compare saved content volume against active intention progress and Information Sufficiency.",
    ),
    CapabilitySpec(
        id="misunderstood_message_clarification",
        number=7,
        name="Misunderstood Message Clarification",
        short_description="Decode ambiguous DMs, jargon-heavy posts, or tone-unclear messages.",
        keywords=("misunderstood", "clarify", "what does this mean", "ambiguous", "tone", "jargon", "dm", "message"),
        suggested_prompt="Clarify an ambiguous social media message or jargon-heavy post and suggest safe follow-up questions.",
        reasoning_focus="Break down literal meaning, possible interpretations, and clarifying questions without assuming unstated intent.",
    ),
    CapabilitySpec(
        id="contradictory_advice_reasoning",
        number=8,
        name="Contradictory Advice Reasoning",
        short_description="Reconcile conflicting recommendations from different creators or posts.",
        keywords=("contradict", "conflict", "opposite", "versus", "vs", "disagree", "conflicting advice"),
        suggested_prompt="Compare conflicting advice in my saved posts and explain the trade-offs and context for each.",
        reasoning_focus="Surface conflicting claims from Knowledge Delta, explain context-dependent trade-offs, and log unresolved contradictions.",
    ),
    CapabilitySpec(
        id="forgotten_intention_recovery",
        number=9,
        name="Forgotten Intention Recovery",
        short_description="Resurface stalled goals you meant to act on weeks ago.",
        keywords=("forgotten intention", "stalled", "meant to", "old goal", "abandoned", "neglected"),
        suggested_prompt="Show me my stalled or forgotten intentions and what unresolved requirements are blocking them.",
        reasoning_focus="Inspect non-completed intentions, highlight unresolved Information Debt, and propose a minimal next action.",
    ),
    CapabilitySpec(
        id="information_overload_reduction",
        number=10,
        name="Information Overload Reduction",
        short_description="Distill sprawling threads and saved piles into concise, actionable synthesis.",
        keywords=("overload", "too much", "summarize", "overwhelmed", "simplify", "distill", "tl;dr"),
        suggested_prompt="Reduce information overload across my saved posts into a concise, non-redundant summary.",
        reasoning_focus="Cluster overlapping points, eliminate duplicates, and present only unique, goal-relevant takeaways.",
    ),
    CapabilitySpec(
        id="repeated_searching_prevention",
        number=11,
        name="Repeated Searching Prevention",
        short_description="Check your personal memory first before re-searching topics you already solved.",
        keywords=("already searched", "keep searching", "look up again", "re-search", "previous solution", "before i search", "search again", "already saved"),
        suggested_prompt="Check if I have already saved a solution for this topic before I search again.",
        reasoning_focus="Query Semantic Episodic Memory for high-similarity historical solutions and present them immediately.",
    ),
    CapabilitySpec(
        id="unfinished_learning_reconstruction",
        number=12,
        name="Unfinished Learning Reconstruction",
        short_description="Rebuild a coherent learning path from fragmented clips, notes, and threads.",
        keywords=("learning", "study", "course", "roadmap", "reconstruct", "unfinished", "notes"),
        suggested_prompt="Reconstruct a structured learning sequence from my fragmented saved study posts.",
        reasoning_focus="Order retrieved content logically, identify missing foundational links in Information Debt, and map to learning intention.",
    ),
    CapabilitySpec(
        id="shared_content_organization",
        number=13,
        name="Shared Content Organization",
        short_description="Categorize links and posts shared by friends or teams by real purpose.",
        keywords=("shared", "friend sent", "organize", "categorize", "group", "collection", "tag"),
        suggested_prompt="Organize these shared links by purpose and map them to my existing or new intentions.",
        reasoning_focus="Classify platform, topic, and purpose, and link content to matching Intent DNA records.",
    ),
    CapabilitySpec(
        id="meaningless_engagement_analysis",
        number=14,
        name="Meaningless Engagement Analysis",
        short_description="Distinguish performative hype or clickbait from genuinely useful signal.",
        keywords=("clickbait", "hype", "engagement", "meaningless", "ragebait", "signal", "noise", "worth it"),
        suggested_prompt="Evaluate whether this viral post has actionable substance or is mostly engagement bait.",
        reasoning_focus="Check for unsupported claims, missing evidence, and actual alignment with confirmed user intentions.",
    ),
    CapabilitySpec(
        id="unfulfilled_intention_tracking",
        number=15,
        name="Unfulfilled Intention Tracking",
        short_description="Track goals from information gathering through real-world outcome closure.",
        keywords=("track", "outcome", "unfulfilled", "progress", "complete", "finish", "closure", "status"),
        suggested_prompt="Review my unfulfilled intentions and check whether I have sufficient information to take action.",
        reasoning_focus="Evaluate Information Sufficiency vs Outcome Closure; never mark complete without user confirmation or evidence.",
    ),
)

CAPABILITY_BY_ID: dict[str, CapabilitySpec] = {c.id: c for c in CAPABILITIES}

GENERAL_CHAT_CAPABILITY = CapabilitySpec(
    id="general_chat",
    number=0,
    name="General Conversation",
    short_description="Natural, adaptive conversation without forcing a fixed workflow or predefined goal.",
    keywords=(),
    suggested_prompt="",
    reasoning_focus="Understand the user's current request naturally and adapt directly to their intent, language, and level of detail.",
)


def detect_capability(query: str, manual_capability_id: str | None = None) -> CapabilitySpec:
    """Select capability explicitly if provided, otherwise route only on clear signals; default to general_chat."""
    if manual_capability_id and manual_capability_id in CAPABILITY_BY_ID:
        return CAPABILITY_BY_ID[manual_capability_id]

    q = query.lower().strip()
    best_cap = GENERAL_CHAT_CAPABILITY
    best_score = 0
    for cap in CAPABILITIES:
        score = sum(3 if " " in kw else 1 for kw in cap.keywords if kw in q)
        if score > best_score:
            best_score = score
            best_cap = cap

    if best_score == 0:
        if any(w in q for w in ("saved post", "bookmark", "saved link", "saved video", "saved article")):
            return CAPABILITY_BY_ID["lost_content_retrieval"]
        return GENERAL_CHAT_CAPABILITY

    return best_cap
