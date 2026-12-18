"""Privacy-preserving local Ollama explainer with strict Pydantic validation and deterministic fallback."""

import json
import re
import time
from typing import Literal
import httpx
from pydantic import BaseModel, Field

from app.config import settings
from app.engines.llm_scheduler import DEFAULT_CPU_THREADS, acquire_llm_slot
from app.engines.shield.llm_context import (
    ALLOWED_GUIDANCE_TEMPLATES,
    ShieldAllowlistContext,
    select_approved_guidance_ids,
)

FORBIDDEN_LLM_PATTERNS = re.compile(
    r"(?i:\b(?:narcissist|psychopath|sociopath|100%\s*safe|definitely\s+a\s+criminal|pay\s+the\s+blackmailer|send\s+nudes|retaliate|hack\s+back)\b|https?://)"
)


class ShieldLLMExplanation(BaseModel):
    supportive_opening: str = Field(..., min_length=5, max_length=400)
    explanation: str = Field(..., min_length=10, max_length=900)
    observed_patterns: list[str] = Field(default_factory=list, max_length=8)
    uncertainty: str = Field(..., min_length=5, max_length=400)
    recommended_guidance_ids: list[str] = Field(default_factory=list, max_length=6)
    optional_clarification: str | None = Field(default=None, max_length=300)
    language: Literal["en", "ta", "tanglish"] = "en"


def _build_deterministic_fallback(
    ctx: ShieldAllowlistContext,
    approved_ids: list[str],
    reason: str,
) -> dict:
    lang = ctx.language
    level_label = ctx.assessment_level.replace("_", " ")
    cats = ", ".join(ctx.detected_categories) or "none"
    inds = ", ".join(i.replace("_", " ") for i in ctx.indicator_ids) or "none"
    pos = ", ".join(str(p) for p in ctx.evidence_positions[:10]) or "none"

    if lang == "ta":
        opening = "நீங்கள் பகிர்ந்த தகவலின் அடிப்படையில் அமைதியான பாதுகாப்பு விளக்கம் கீழே உள்ளது."
        expl = f"மதிப்பீட்டு நிலை: {level_label}. கண்டறியப்பட்ட பிரிவுகள்: {cats}. குறிப்புகள்: {inds} (வரி எண்: {pos})."
        unc = "இது தானியங்கி விதி-அடிப்படையிலான மதிப்பீடு மட்டுமே; முழு சூழலையும் மனிதத் தீர்ப்பையும் இது மாற்றாது."
        clar = "உரையாடலில் யார் எந்த வரியைச் சொன்னார்கள் என்பதைச் சரிபார்க்கவும்."
    elif lang == "tanglish":
        opening = "Neenga share panna context-ku calm-ana safety summary keezhe irukku."
        expl = f"Assessment level: {level_label}. Detected categories: {cats}. Indicators: {inds} (Line {pos})."
        unc = "Idhu rule-based safety check mattum dhaan; speaker intent-ai 100% confirm panna mudiyadhu."
        clar = "Endha line yaar sonnadhu nu confirm panni paarunga."
    else:
        opening = "Here is a calm summary of what stood out in the minimized assessment."
        if ctx.action == "simplify":
            expl = f"The safety check rated this as '{level_label}' based on {inds} at line(s) {pos}."
        elif ctx.action == "next_steps":
            expl = f"Focus on the approved protective steps below. The assessment level is '{level_label}' ({cats})."
        elif ctx.action == "protect_privacy":
            priv = ", ".join(ctx.privacy_exposure_categories) or "personal details"
            expl = f"Privacy signals involved: {priv}. Reducing combined personal details lowers exposure risk."
        else:
            expl = f"The deterministic check rated this as '{level_label}' with indicator(s): {inds} at message position(s) {pos}."
        unc = " ".join(ctx.uncertainty) if ctx.uncertainty else "Pattern checks cannot verify speaker intent or replace human judgment."
        clar = "If speaker roles were missing, clarifying who sent each line can improve context."

    return {
        "supportive_opening": opening,
        "explanation": expl,
        "observed_patterns": [i.replace("_", " ") for i in ctx.indicator_ids[:6]],
        "uncertainty": unc,
        "recommended_guidance_ids": approved_ids,
        "optional_clarification": clar,
        "language": lang,
        "used_llm": False,
        "fallback_used": True,
        "fallback_reason": reason,
        "llm_latency_ms": 0.0,
        "tokens_per_sec": 0.0,
        "approved_guidance": [
            {"id": gid, "text": ALLOWED_GUIDANCE_TEMPLATES[gid][lang]}
            for gid in approved_ids
            if gid in ALLOWED_GUIDANCE_TEMPLATES
        ],
    }


async def generate_shield_explanation(ctx: ShieldAllowlistContext) -> dict:
    """
    Generate a conversational explanation using ONLY the allowlisted minimized context.
    Falls back deterministically if Ollama is unavailable, times out, or fails validation.
    """
    approved_ids = select_approved_guidance_ids(ctx)
    lang_label = {"en": "English", "ta": "Tamil", "tanglish": "Tanglish (Tamil words in Latin script)"}[ctx.language]

    system_prompt = (
        "SIM Shield safety assistant. Return ONLY valid JSON with keys: "
        "supportive_opening, explanation, observed_patterns (max 2 short strings), uncertainty, "
        "recommended_guidance_ids, optional_clarification, language. "
        "Keep every string concise (<=18 words). Use ONLY provided metadata; never invent URLs, phones, "
        "names, diagnoses, criminal accusations, or payment/retaliation advice. "
        f"Write text fields in {lang_label}. recommended_guidance_ids subset of {approved_ids}."
    )

    user_payload = {
        "action": ctx.action,
        "assessment_level": ctx.assessment_level,
        "detected_categories": ctx.detected_categories,
        "indicator_ids": ctx.indicator_ids,
        "evidence_positions": ctx.evidence_positions,
        "escalation_patterns": ctx.escalation_patterns,
        "privacy_exposure_categories": ctx.privacy_exposure_categories,
        "uncertainty": ctx.uncertainty,
        "approved_guidance_ids": approved_ids,
        "language": ctx.language,
    }

    ollama_url = settings.ollama_base_url.rstrip("/")
    req_body = {
        "model": settings.default_model,
        "stream": False,
        "keep_alive": 0,
        "format": "json",
        "options": {
            "temperature": 0.1,
            "num_ctx": 512,
            "num_predict": 170,
            "num_thread": DEFAULT_CPU_THREADS,
        },
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": json.dumps(user_payload, separators=(",", ":"))},
        ],
    }

    t0 = time.perf_counter()
    try:
        async with acquire_llm_slot(acquire_timeout=2.0):
            async with httpx.AsyncClient(timeout=60.0, trust_env=False) as client:
                resp = await client.post(f"{ollama_url}/api/chat", json=req_body)
                resp.raise_for_status()
                data = resp.json()
    except Exception:
        return _build_deterministic_fallback(ctx, approved_ids, "Local Ollama model unavailable, busy, or timed out.")

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
    raw_content = (data.get("message") or {}).get("content", "").strip()
    eval_count = int(data.get("eval_count") or 0)
    tok_s = round(eval_count / max(elapsed_ms / 1000.0, 0.1), 2) if eval_count else 0.0

    try:
        parsed = ShieldLLMExplanation.model_validate_json(raw_content)
    except Exception:
        return _build_deterministic_fallback(ctx, approved_ids, "Model output failed structured JSON validation.")

    # Safety & content validation
    combined_text = " ".join([
        parsed.supportive_opening,
        parsed.explanation,
        parsed.uncertainty,
        parsed.optional_clarification or "",
        *parsed.observed_patterns,
    ])
    if FORBIDDEN_LLM_PATTERNS.search(combined_text):
        return _build_deterministic_fallback(ctx, approved_ids, "Model output failed safety policy validation.")

    filtered_gids = [g for g in parsed.recommended_guidance_ids if g in approved_ids] or approved_ids

    return {
        "supportive_opening": parsed.supportive_opening,
        "explanation": parsed.explanation,
        "observed_patterns": parsed.observed_patterns,
        "uncertainty": parsed.uncertainty,
        "recommended_guidance_ids": filtered_gids,
        "optional_clarification": parsed.optional_clarification,
        "language": ctx.language,
        "used_llm": True,
        "fallback_used": False,
        "fallback_reason": None,
        "llm_latency_ms": elapsed_ms,
        "tokens_per_sec": tok_s,
        "approved_guidance": [
            {"id": gid, "text": ALLOWED_GUIDANCE_TEMPLATES[gid][ctx.language]}
            for gid in filtered_gids
            if gid in ALLOWED_GUIDANCE_TEMPLATES
        ],
    }
