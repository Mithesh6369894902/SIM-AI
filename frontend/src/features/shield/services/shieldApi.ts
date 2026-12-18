import type {
  ShieldAnalyzeResult,
  ShieldExplainAction,
  ShieldExplainResult,
  ShieldLanguage,
  ShieldStatus,
} from "../types/shield";
import { API_ORIGIN, IS_HOSTED_DEPLOYMENT } from "../../../config/env";
import {
  analyzeLocallyInBrowser,
  explainLocallyInBrowser,
  getBrowserShieldStatus,
} from "./browserShieldEngine";

const SHIELD_BASE = `${API_ORIGIN}/api/shield`;

function shouldUseBrowserShield(): boolean {
  // In hosted/cloud deployments or Offline Mode, Shield MUST stay 100% on-device.
  return IS_HOSTED_DEPLOYMENT || (typeof navigator !== "undefined" && !navigator.onLine);
}

export async function fetchShieldStatus(signal?: AbortSignal): Promise<ShieldStatus> {
  if (shouldUseBrowserShield()) {
    return getBrowserShieldStatus();
  }
  const res = await fetch(`${SHIELD_BASE}/status`, {
    method: "GET",
    cache: "no-store",
    signal,
  });
  if (!res.ok) {
    throw new Error("Shield service unavailable.");
  }
  return res.json() as Promise<ShieldStatus>;
}

async function fetchShieldToken(signal?: AbortSignal): Promise<string> {
  const res = await fetch(`${SHIELD_BASE}/token`, {
    method: "GET",
    cache: "no-store",
    signal,
  });
  if (!res.ok) {
    throw new Error("Unable to initialize private session token.");
  }
  const data = (await res.json()) as { token: string };
  return data.token;
}

export async function analyzePrivately(
  text: string,
  signal?: AbortSignal
): Promise<ShieldAnalyzeResult> {
  if (shouldUseBrowserShield()) {
    return analyzeLocallyInBrowser(text);
  }
  const token = await fetchShieldToken(signal);
  const res = await fetch(`${SHIELD_BASE}/analyze`, {
    method: "POST",
    cache: "no-store",
    headers: {
      "Content-Type": "application/json",
      "X-Shield": token,
    },
    body: JSON.stringify({ text, include_masked_text: true }),
    signal,
  });

  if (!res.ok) {
    let msg = "Private analysis could not be completed.";
    try {
      const err = await res.json();
      if (err?.detail) msg = String(err.detail);
    } catch {
      // keep generic sanitized message
    }
    throw new Error(msg);
  }
  return res.json() as Promise<ShieldAnalyzeResult>;
}

export async function explainAssessmentPrivately(
  assessment: ShieldAnalyzeResult,
  language: ShieldLanguage,
  action: ShieldExplainAction,
  signal?: AbortSignal
): Promise<ShieldExplainResult> {
  if (shouldUseBrowserShield()) {
    return explainLocallyInBrowser(assessment, language, action);
  }
  const token = await fetchShieldToken(signal);
  // Strict allowlist payload: never send raw or masked conversation text
  const allowlistPayload = {
    assessment_level: assessment.assessment_level,
    detected_categories: assessment.detected_categories,
    indicator_ids: assessment.indicators.map((i) => i.indicator_id),
    evidence_positions: assessment.evidence_positions,
    escalation_patterns: assessment.escalation_patterns.map((e) => e.pattern_id),
    privacy_exposure_categories: assessment.privacy_exposure_categories,
    uncertainty: assessment.uncertainty,
    language,
    action,
  };

  const res = await fetch(`${SHIELD_BASE}/explain`, {
    method: "POST",
    cache: "no-store",
    headers: {
      "Content-Type": "application/json",
      "X-Shield": token,
    },
    body: JSON.stringify(allowlistPayload),
    signal,
  });

  if (!res.ok) {
    throw new Error("Local AI explanation could not be generated.");
  }
  return res.json() as Promise<ShieldExplainResult>;
}
