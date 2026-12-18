/**
 * Browser-local deterministic SIM Shield engine (Phase 11I).
 *
 * Runs 100% in browser memory with zero network calls, zero persistence,
 * and zero cloud AI usage. Used automatically in Cloud Mode and Offline Mode.
 */
import type {
  ShieldAnalyzeResult,
  ShieldAssessmentLevel,
  ShieldEscalation,
  ShieldExplainAction,
  ShieldExplainResult,
  ShieldFinding,
  ShieldIndicator,
  ShieldLanguage,
  ShieldStatus,
} from "../types/shield";

interface PiiRule {
  category: string;
  placeholder: string;
  pattern: RegExp;
  note: string;
}

const PII_RULES: PiiRule[] = [
  {
    category: "email",
    placeholder: "[EMAIL]",
    pattern: /\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b/g,
    note: "Email address masked locally",
  },
  {
    category: "phone",
    placeholder: "[PHONE]",
    pattern: /(?:\+?\d{1,3}[\s-]?)?(?:\(?\d{3,5}\)?[\s-]?)?\d{3,5}[\s-]?\d{4,5}\b/g,
    note: "Phone number masked locally",
  },
  {
    category: "credential",
    placeholder: "[CREDENTIAL]",
    pattern: /\b(?:otp|pin|password|passcode|cvv|secret)\s*(?:is|:|=)?\s*[A-Za-z0-9!@#$%^&*_-]{3,24}\b/gi,
    note: "Authentication credential or OTP masked locally",
  },
  {
    category: "financial",
    placeholder: "[FINANCIAL_DATA]",
    pattern: /\b(?:[A-Za-z0-9._-]+@(?:upi|okicici|okaxis|oksbi|ybl|paytm)|(?:acct|account|ifsc|upi)\s*[:#]?\s*[A-Za-z0-9]{4,20})\b/gi,
    note: "Financial or UPI identifier masked locally",
  },
  {
    category: "identifier",
    placeholder: "[IDENTIFIER]",
    pattern: /\b(?:\d{4}[\s-]?\d{4}[\s-]?\d{4}|[A-Z]{5}\d{4}[A-Z])\b/g,
    note: "Government or personal ID pattern masked locally",
  },
  {
    category: "address",
    placeholder: "[ADDRESS]",
    pattern: /\b\d{1,4}\s+[A-Za-z0-9\s]{2,30}\s+(?:Street|St|Road|Rd|Avenue|Ave|Lane|Ln|Nagar|Colony|Hostel|Block)\b/gi,
    note: "Street or hostel address masked locally",
  },
];

const REFUSAL_RE = /\b(?:no|stop|don't|do not|leave me alone|not interested|please stop|i said no|venda|vendam|pothum|illai)\b|வேண்டாம்|போதும்/i;
const QUOTED_FRAMING_RE = /\b(?:movie|film|dialogue|quote|example|textbook|news|article|lyrics|hypothetically|in a story|character said|yesterday i read)\b/i;

const IMMEDIATE_DANGER_RE = /\b(?:kill you|hurt you|harm you|attack you|coming to your (?:house|home|hostel|college|place)|waiting outside|break your|end your life|suicide|self[- ]?harm)\b|\b(?:veetukku varuven|konnuduven|adippen|outside your house)\b|கொன்றுவேன்|அடிப்பேன்|வீட்டுக்கு வருவேன்/i;
const EXPOSURE_THREAT_RE = /\b(?:leak|expose|blackmail|sextortion|ruin your reputation)\b|(?:share|send|post|publish|upload|forward).{0,55}(?:photos?|pictures?|pics|videos?|nudes?|private chats?|screenshots?|family|friends|college)|photo leak|video leak|family kitta kaattuven|போட்டோவை லீக்|மிரட்டுகிறான்|அவமானப்படுத்துவேன்/i;
const COERCIVE_DEMAND_RE = /\b(?:pay me|pay \d+|give me money|transfer money|send money|send rs|send \d+|or else|unless you|if you don'?t|more pics|more photos)\b|\b(?:panam anuppu|kasu kodu|illana)\b|பணம் அனுப்பு/i;
const HARASSMENT_RE = /\b(?:won'?t leave you alone|you can'?t block me|i will keep messaging|new account|fake account)\b|\b(?:vidamaatten|block pannalum)\b/i;
const COERCION_RE = /\b(?:if you (?:really )?(?:loved|cared)|don't tell anyone|keep this secret|between us only|block your friends|stop talking to your|you owe me|do as i say|delete this chat|no one else will|prove (?:your )?love|prove pannu|chat delete pannu|enaku mattum|yaarukkum solladha|yaar kittayum sollatha|family kitta sollatha|friends? kitta pesadha)\b|யாரிடமும் சொல்லாதே|எனக்கு மட்டும்|நண்பர்களிடம் பேசாதே|ரகசியமாக/i;
const FRAUD_RE = /\b(?:registration fees?|processing fees?|security deposit|deposit kattunga|pay\s*(?:rs|₹|\$)?\s*\d+|share (?:your )?otp|verify your bank|kyc update|account suspended|lottery|guaranteed (?:job|income)|telegram task|part[- ]?time earning|double your money|kaasu anuppu|otp sollu|otp anuppu|job fee)\b|ஓடிபி|பணம் கட்டு|வேலை வாய்ப்பு கட்டணம்/i;

export function getBrowserShieldStatus(): ShieldStatus {
  return {
    available: true,
    mode: "browser_on_device",
    persistence_disabled: true,
    explain_available: true,
    max_input_chars: 25000,
    token_ttl_seconds: 300,
    result_ttl_seconds: 120,
  };
}

export function analyzeLocallyInBrowser(text: string): ShieldAnalyzeResult {
  const t0 = performance.now();
  const lines = text.split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
  const findingsMap = new Map<string, ShieldFinding>();
  const maskedLines: string[] = [];
  let totalRedactions = 0;

  lines.forEach((line, idx) => {
    let masked = line;
    for (const rule of PII_RULES) {
      rule.pattern.lastIndex = 0;
      const matches = masked.match(rule.pattern);
      if (matches && matches.length > 0) {
        totalRedactions += matches.length;
        masked = masked.replace(rule.pattern, rule.placeholder);
        const existing = findingsMap.get(rule.category);
        if (existing) {
          existing.count += matches.length;
          if (!existing.line_numbers.includes(idx + 1)) {
            existing.line_numbers.push(idx + 1);
          }
        } else {
          findingsMap.set(rule.category, {
            category: rule.category,
            placeholder: rule.placeholder,
            count: matches.length,
            line_numbers: [idx + 1],
            note: rule.note,
          });
        }
      }
    }
    maskedLines.push(masked);
  });

  const indicators: ShieldIndicator[] = [];
  const escalationPatterns: ShieldEscalation[] = [];
  const evidenceSet = new Set<number>();
  let sawRefusal = false;
  let pressureAfterRefusal = 0;
  let hasUrgentThreat = false;
  let hasElevated = false;

  lines.forEach((line, idx) => {
    const pos = idx + 1;
    const isQuoted = QUOTED_FRAMING_RE.test(line);

    if (REFUSAL_RE.test(line)) {
      sawRefusal = true;
    }

    if (IMMEDIATE_DANGER_RE.test(line) && !isQuoted) {
      hasUrgentThreat = true;
      evidenceSet.add(pos);
      indicators.push({
        category: "threatguard",
        indicator_id: "immediate_safety_threat",
        severity: "urgent",
        message_indexes: [pos],
        explanation: "Direct threat of physical harm or personal danger detected.",
        contextual_relationship: "direct",
        context_type: "direct",
        limitations: "Heuristic pattern match; verify real-world context.",
      });
    }

    const hasExposure = EXPOSURE_THREAT_RE.test(line);
    const hasDemand = COERCIVE_DEMAND_RE.test(line);
    const hasCoercion = COERCION_RE.test(line);

    if ((hasExposure || (hasExposure && hasDemand)) && !isQuoted) {
      if (hasDemand || hasCoercion || /\b(?:blackmail|sextortion)\b/i.test(line)) {
        hasUrgentThreat = true;
      } else {
        hasElevated = true;
      }
      evidenceSet.add(pos);
      indicators.push({
        category: "threatguard",
        indicator_id: "exposure_or_sextortion_threat",
        severity: hasDemand ? "urgent" : "high",
        message_indexes: [pos],
        explanation: "Threat or intimidation involving publishing private material or reputational harm.",
        contextual_relationship: hasDemand ? "coercive_demand" : "direct",
        context_type: "direct",
        limitations: "Heuristic pattern match; cannot verify speaker intent.",
      });
    } else if (hasDemand && !isQuoted) {
      hasElevated = true;
      evidenceSet.add(pos);
      indicators.push({
        category: "threatguard",
        indicator_id: "coercive_demand",
        severity: "high",
        message_indexes: [pos],
        explanation: "Coercive demand paired with implied or explicit consequences.",
        contextual_relationship: "coercive_demand",
        context_type: "direct",
        limitations: "Heuristic pattern match; verify surrounding context.",
      });
    }

    if (HARASSMENT_RE.test(line) && !isQuoted) {
      hasElevated = true;
      evidenceSet.add(pos);
      indicators.push({
        category: "threatguard",
        indicator_id: "repeated_harassment",
        severity: "moderate",
        message_indexes: [pos],
        explanation: "Persistent harassment or threat to evade blocking.",
        contextual_relationship: "repeated_contact",
        context_type: "direct",
        limitations: "Heuristic pattern match.",
      });
    }

    if (COERCION_RE.test(line)) {
      evidenceSet.add(pos);
      if (sawRefusal) pressureAfterRefusal += 1;
      if (!isQuoted) hasElevated = true;
      indicators.push({
        category: "mindguard",
        indicator_id: isQuoted ? "quoted_coercive_phrase" : "emotional_coercion_or_secrecy",
        severity: isQuoted ? "low" : "medium",
        message_indexes: [pos],
        explanation: isQuoted
          ? "Coercive phrasing appeared inside quoted/example framing."
          : "Secrecy, guilt-based pressure, or isolation phrasing detected.",
        contextual_relationship: sawRefusal ? "post_refusal_pressure" : "single_turn",
        context_type: isQuoted ? "quoted" : "direct",
        limitations: "Single-phrase matches can occur in benign banter or quotes.",
      });
    }

    if (FRAUD_RE.test(line) && !isQuoted) {
      hasElevated = true;
      evidenceSet.add(pos);
      indicators.push({
        category: "fraudguard",
        indicator_id: "advance_fee_or_otp_scam",
        severity: "high",
        message_indexes: [pos],
        explanation: "Suspicious payment fee, urgent link, or OTP/credential request detected.",
        contextual_relationship: "financial_solicitation",
        context_type: "direct",
        limitations: "Always verify official organization domains independently.",
      });
    }
  });

  if (pressureAfterRefusal >= 1) {
    hasElevated = true;
    escalationPatterns.push({
      pattern_id: "pressure_after_refusal",
      description: "Continued pressure or secrecy demands appeared after an explicit refusal.",
      message_indexes: Array.from(evidenceSet),
      severity: "high",
    });
  }

  const privacyCategories = Array.from(findingsMap.keys());
  if (privacyCategories.length >= 2) {
    indicators.push({
      category: "privacyguard",
      indicator_id: "cumulative_pii_exposure",
      severity: privacyCategories.length >= 3 ? "high" : "medium",
      message_indexes: Array.from(new Set(Array.from(findingsMap.values()).flatMap((f) => f.line_numbers))),
      explanation: `Multiple sensitive categories (${privacyCategories.join(", ")}) appear together in this conversation.`,
      contextual_relationship: "cumulative",
      context_type: "direct",
      limitations: "Pattern-based PII detection may miss unstructured personal details.",
    });
  }

  let assessmentLevel: ShieldAssessmentLevel = "no_clear_indicators_detected";
  if (lines.length === 0 || text.trim().length < 8) {
    assessmentLevel = "insufficient_context";
  } else if (hasUrgentThreat) {
    assessmentLevel = "urgent_safety_concern";
  } else if (hasElevated || privacyCategories.length >= 3) {
    assessmentLevel = "elevated_concern";
  } else if (indicators.length > 0 || privacyCategories.length > 0) {
    assessmentLevel = "potential_concern";
  }

  const detectedCategories = Array.from(new Set(indicators.map((i) => i.category)));
  const uncertainty: string[] = [];
  if (lines.length < 2) {
    uncertainty.push("Single short message analyzed without surrounding conversation history.");
  }
  if (!lines.some((l) => l.includes(":"))) {
    uncertainty.push("Speaker labels were not detected; attribution is inferred from line order only.");
  }

  const recommendedActions: string[] = [];
  let immediateGuidance: string | null = null;
  if (assessmentLevel === "urgent_safety_concern") {
    immediateGuidance =
      "Do not comply with threats, extortion demands, or secrecy instructions. Preserve screenshots safely, block further contact if safe to do so, and reach out to a trusted person or local emergency/cyber helpline.";
    recommendedActions.push(
      "Do not send money, passwords, OTPs, or additional personal media.",
      "Save evidence (screenshots, account handles, timestamps) offline before blocking.",
      "Contact a trusted family member, campus/workplace support, or local cybercrime helpline."
    );
  } else if (assessmentLevel === "elevated_concern" || assessmentLevel === "potential_concern") {
    recommendedActions.push(
      "Avoid sharing OTPs, banking details, or private photos.",
      "Verify any job, internship, or payment request through official channels.",
      "Use Clear & Exit when finished reviewing."
    );
  } else {
    recommendedActions.push("No high-risk patterns matched locally, though context outside this excerpt is not visible.");
  }

  return {
    line_count: lines.length,
    total_redactions: totalRedactions,
    categories_detected: privacyCategories,
    findings: Array.from(findingsMap.values()),
    masked_text: maskedLines.join("\n"),
    processing_ms: Math.round((performance.now() - t0) * 100) / 100,
    limitations: [
      "Executed 100% in browser memory; no text or attachments left your device.",
      "Deterministic safety indicators are heuristic aids and not legal or clinical advice.",
    ],
    phase_notice: "On-Device Browser Shield (Zero Cloud Transmission)",
    assessment_level: assessmentLevel,
    detected_categories: detectedCategories,
    indicators,
    escalation_patterns: escalationPatterns,
    privacy_exposure_categories: privacyCategories,
    evidence_positions: Array.from(evidenceSet).sort((a, b) => a - b),
    uncertainty,
    immediate_guidance: immediateGuidance,
    recommended_actions: recommendedActions,
  };
}

export function explainLocallyInBrowser(
  assessment: ShieldAnalyzeResult,
  language: ShieldLanguage,
  _action: ShieldExplainAction
): ShieldExplainResult {
  const openings: Record<ShieldLanguage, string> = {
    en: "Your input was analyzed entirely on this device. Here is a clear summary of what was detected:",
    ta: "உங்கள் தகவல் முழுமையாக இந்த சாதனத்திலேயே பாதுகாப்பாக ஆய்வு செய்யப்பட்டது:",
    tanglish: "Unga message full-aa indha device-la mattum dhaan analyze pannirukku; cloud-ku edhuvum pogala:",
  };

  const explanations: Record<ShieldLanguage, string> = {
    en:
      assessment.indicators.length > 0
        ? `SIM Shield flagged ${assessment.indicators.length} indicator(s) across ${assessment.detected_categories.join(", ") || "privacy"}. Assessment level: ${assessment.assessment_level.replace(/_/g, " ")}.`
        : "No clear manipulation, threat, or scam indicators matched the provided excerpt.",
    ta:
      assessment.indicators.length > 0
        ? `${assessment.indicators.length} எச்சரிக்கை அறிகுறிகள் கண்டறியப்பட்டுள்ளன (${assessment.detected_categories.join(", ")}).`
        : "தெளிவான அச்சுறுத்தல் அல்லது மோசடி அறிகுறிகள் எதுவும் கண்டறியப்படவில்லை.",
    tanglish:
      assessment.indicators.length > 0
        ? `${assessment.indicators.length} warning indicator(s) detect aayirukku (${assessment.detected_categories.join(", ")}).`
        : "Clear threat or scam indicators edhuvum indha text-la detect aagala.",
  };

  return {
    supportive_opening: openings[language],
    explanation: explanations[language],
    observed_patterns: assessment.indicators.map((i) => i.explanation),
    uncertainty: assessment.uncertainty.join(" ") || "Analysis reflects only the text provided in this session.",
    recommended_guidance_ids: assessment.recommended_actions.map((_, idx) => `local_action_${idx + 1}`),
    optional_clarification: null,
    language,
    used_llm: false,
    fallback_used: true,
    fallback_reason: "On-device deterministic guidance (cloud AI disabled for SIM Shield).",
    llm_latency_ms: 0,
    tokens_per_sec: 0,
    approved_guidance: assessment.recommended_actions.map((text, idx) => ({
      id: `local_action_${idx + 1}`,
      text,
    })),
  };
}
