"""Strict allowlist context builder for Shield local LLM explanations.

Never accepts raw conversation text, PII, emails, phone numbers, locations, or arbitrary prompts.
"""

from typing import Literal
from pydantic import BaseModel, Field, field_validator
from app.engines.shield.types import AssessmentLevel

ALLOWED_GUIDANCE_TEMPLATES: dict[str, dict[str, str]] = {
    "urgent_safety": {
        "en": "If you may be in immediate physical danger, move to a safer place and contact local emergency services (e.g., 112 in India).",
        "ta": "உடனடி உடல் ஆபத்து இருந்தால், பாதுகாப்பான இடத்திற்குச் சென்று உள்ளூர் அவசர சேவைகளை (இந்தியாவில் 112) தொடர்பு கொள்ளவும்.",
        "tanglish": "Immediate physical danger irundhal, safe-ana idathukku poi emergency services (India-la 112) contact pannunga.",
    },
    "no_payment_preserve_evidence": {
        "en": "Do not pay or send more material. If safe, record account names, dates, and URLs before blocking and reporting at cybercrime.gov.in (1930).",
        "ta": "பணம் அனுப்பவோ மேலும் படங்களைப் பகிரவோ வேண்டாம். பாதுகாப்பாக இருந்தால் கணக்கு விவரங்களைச் சேமித்து cybercrime.gov.in (1930) இல் புகார் செய்யவும்.",
        "tanglish": "Panam anuppadheenga, extra photos share pannadheenga. Safe-ah irundhal account details save panni cybercrime.gov.in (1930)-la report pannunga.",
    },
    "boundary_and_support": {
        "en": "You owe no one an immediate reply. Consider pausing the chat and speaking with a trusted friend, family member, or counselor.",
        "ta": "யாருக்கும் உடனடியாக பதிலளிக்க வேண்டிய கட்டாயம் இல்லை. உரையாடலை நிறுத்தி நம்பிக்கையானவர்களிடம் பேசவும்.",
        "tanglish": "Yaarukkum udane reply panna vendiya avasiyam illai. Chat-ai pause panni nambikkaiyana friend alladhu family kitta pesunga.",
    },
    "privacy_minimization": {
        "en": "Avoid sharing location, routine, phone, or institutional IDs together. Change any exposed passwords or OTPs from a trusted device.",
        "ta": "இருப்பிடம், தினசரி நேரம், தொலைபேசி எண் ஆகியவற்றை ஒன்றாகப் பகிர வேண்டாம். OTP அல்லது கடவுச்சொல் பகிரப்பட்டால் உடனே மாற்றவும்.",
        "tanglish": "Location, routine, phone number ellam onna share pannadheenga. OTP or password share aagirundhal udane mathunga.",
    },
    "scam_verification": {
        "en": "Legitimate employers do not ask for upfront registration fees or OTPs. Verify offers only via official websites.",
        "ta": "சட்டபூர்வமான நிறுவனங்கள் முன்பணம் அல்லது OTP கேட்காது. அதிகாரப்பூர்வ இணையதளம் மூலம் மட்டும் சரிபார்க்கவும்.",
        "tanglish": "Genuine companies registration fee alladhu OTP kekka maattanga. Official website vazhiya mattum verify pannunga.",
    },
}


class ShieldAllowlistContext(BaseModel):
    assessment_level: AssessmentLevel
    detected_categories: list[Literal["mindguard", "threatguard", "privacyguard", "fraudguard"]] = Field(
        default_factory=list, max_length=10
    )
    indicator_ids: list[str] = Field(default_factory=list, max_length=20)
    evidence_positions: list[int] = Field(default_factory=list, max_length=50)
    escalation_patterns: list[str] = Field(default_factory=list, max_length=10)
    privacy_exposure_categories: list[
        Literal[
            "person",
            "phone",
            "email",
            "address",
            "location",
            "identifier",
            "credential",
            "financial_data",
            "institution",
        ]
    ] = Field(default_factory=list, max_length=12)
    uncertainty: list[str] = Field(default_factory=list, max_length=6)
    language: Literal["en", "ta", "tanglish"] = "en"
    action: Literal["explain", "next_steps", "protect_privacy", "simplify", "patterns"] = "explain"

    @field_validator("indicator_ids", "escalation_patterns")
    @classmethod
    def validate_safe_identifiers(cls, v: list[str]) -> list[str]:
        # Only allow short snake_case / alphanumeric identifiers—never free-form user sentences
        cleaned = []
        for item in v:
            s = item.strip()
            if s and len(s) <= 64 and all(ch.isalnum() or ch in "_-" for ch in s):
                cleaned.append(s)
        return cleaned


def select_approved_guidance_ids(ctx: ShieldAllowlistContext) -> list[str]:
    ids: list[str] = []
    if ctx.assessment_level == "urgent_safety_concern" or "threatguard" in ctx.detected_categories:
        if ctx.assessment_level == "urgent_safety_concern":
            ids.append("urgent_safety")
        ids.append("no_payment_preserve_evidence")
    if "mindguard" in ctx.detected_categories:
        ids.append("boundary_and_support")
    if "privacyguard" in ctx.detected_categories or ctx.privacy_exposure_categories:
        ids.append("privacy_minimization")
    if "fraudguard" in ctx.detected_categories:
        ids.append("scam_verification")
    if not ids:
        ids.append("boundary_and_support")
    return list(dict.fromkeys(ids))
