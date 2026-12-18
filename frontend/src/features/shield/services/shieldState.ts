import { useCallback, useEffect, useRef, useState } from "react";
import { cleanupAllAttachmentState } from "../attachments/attachmentCleanup";
import { terminateOcrWorker } from "../attachments/localOcr";
import {
  validateAttachmentFile,
  type ValidatedAttachment,
} from "../attachments/attachmentValidator";
import {
  extractAttachmentContent,
  type ExtractedAttachmentItem,
} from "../attachments/documentExtractor";
import { analyzePrivately, explainAssessmentPrivately, fetchShieldStatus } from "./shieldApi";
import type {
  ShieldEphemeralState,
  ShieldExplainAction,
  ShieldLanguage,
} from "../types/shield";

/**
 * Isolated ephemeral state lifecycle for SIM Shield.
 * Never reads or writes browser web storage, URL params, or standard chat stores.
 */
export function useShieldEphemeralState() {
  const [state, setState] = useState<ShieldEphemeralState>({
    draftInput: "",
    isProcessing: false,
    errorMessage: null,
    result: null,
    explainLoading: false,
    explanation: null,
    explainError: null,
    explainLanguage: "en",
    expiresAtMs: null,
    remainingSeconds: null,
    backendAvailable: false,
    statusInfo: null,
    wipedBlank: false,
  });

  const [attachments, setAttachments] = useState<ValidatedAttachment[]>([]);
  const [extractedItems, setExtractedItems] = useState<ExtractedAttachmentItem[]>([]);
  const [extractionStage, setExtractionStage] = useState<string | null>(null);

  const attachmentsRef = useRef<ValidatedAttachment[]>([]);
  attachmentsRef.current = attachments;

  const generationRef = useRef(0);
  const abortRef = useRef<AbortController | null>(null);
  const explainAbortRef = useRef<AbortController | null>(null);
  const timerRef = useRef<number | null>(null);

  const stopTimer = useCallback(() => {
    if (timerRef.current !== null) {
      window.clearInterval(timerRef.current);
      timerRef.current = null;
    }
  }, []);

  const clearAll = useCallback(
    (showBlank = false) => {
      generationRef.current += 1;
      abortRef.current?.abort();
      abortRef.current = null;
      explainAbortRef.current?.abort();
      explainAbortRef.current = null;
      stopTimer();
      void cleanupAllAttachmentState(attachmentsRef.current);
      setAttachments([]);
      setExtractedItems([]);
      setExtractionStage(null);
      setState((prev) => ({
        draftInput: "",
        isProcessing: false,
        errorMessage: null,
        result: null,
        explainLoading: false,
        explanation: null,
        explainError: null,
        explainLanguage: prev.explainLanguage,
        expiresAtMs: null,
        remainingSeconds: null,
        backendAvailable: prev.backendAvailable,
        statusInfo: prev.statusInfo,
        wipedBlank: showBlank,
      }));
    },
    [stopTimer]
  );

  useEffect(() => {
    const ctrl = new AbortController();
    fetchShieldStatus(ctrl.signal)
      .then((statusInfo) => {
        setState((prev) => ({
          ...prev,
          backendAvailable: Boolean(statusInfo.available),
          statusInfo,
        }));
      })
      .catch(() => {
        setState((prev) => ({
          ...prev,
          backendAvailable: false,
          statusInfo: null,
        }));
      });
    return () => ctrl.abort();
  }, []);

  useEffect(() => {
    stopTimer();
    if (!state.expiresAtMs) return;

    const checkExpiry = () => {
      const rem = Math.ceil((state.expiresAtMs! - Date.now()) / 1000);
      if (rem <= 0) {
        clearAll(false);
      } else {
        setState((prev) => ({ ...prev, remainingSeconds: rem }));
      }
    };

    checkExpiry();
    timerRef.current = window.setInterval(checkExpiry, 500);
    const onVis = () => {
      if (document.visibilityState === "visible") checkExpiry();
    };
    document.addEventListener("visibilitychange", onVis);

    return () => {
      stopTimer();
      document.removeEventListener("visibilitychange", onVis);
    };
  }, [state.expiresAtMs, clearAll, stopTimer]);

  useEffect(() => {
    const handlePageHide = () => {
      clearAll(false);
    };
    window.addEventListener("pagehide", handlePageHide);
    return () => {
      window.removeEventListener("pagehide", handlePageHide);
      clearAll(false);
    };
  }, [clearAll]);

  const setDraftInput = useCallback((value: string) => {
    setState((prev) => ({ ...prev, draftInput: value, errorMessage: null, wipedBlank: false }));
  }, []);

  const setExplainLanguage = useCallback((lang: ShieldLanguage) => {
    setState((prev) => ({ ...prev, explainLanguage: lang }));
  }, []);

  const addAttachments = useCallback(async (files: FileList | File[]) => {
    setState((prev) => ({ ...prev, errorMessage: null, wipedBlank: false }));
    let current = [...attachmentsRef.current];
    for (const f of Array.from(files)) {
      try {
        const validated = await validateAttachmentFile(f, current);
        current = [...current, validated];
      } catch (err) {
        setState((prev) => ({ ...prev, errorMessage: (err as Error).message }));
        break;
      }
    }
    setAttachments(current);
  }, []);

  const moveAttachment = useCallback((index: number, delta: -1 | 1) => {
    setAttachments((prev) => {
      const target = index + delta;
      if (target < 0 || target >= prev.length) return prev;
      const copy = [...prev];
      const [item] = copy.splice(index, 1);
      copy.splice(target, 0, item);
      return copy;
    });
  }, []);

  const removeAttachment = useCallback((id: string) => {
    setAttachments((prev) => {
      const found = prev.find((a) => a.id === id);
      if (found?.previewUrl) URL.revokeObjectURL(found.previewUrl);
      return prev.filter((a) => a.id !== id);
    });
  }, []);

  const clearAttachments = useCallback(() => {
    void cleanupAllAttachmentState(attachmentsRef.current);
    setAttachments([]);
    setExtractedItems([]);
    setExtractionStage(null);
  }, []);

  const runAnalysisOnText = useCallback(
    async (textToAnalyze: string) => {
      const trimmed = textToAnalyze.trim();
      if (!trimmed || state.isProcessing || !state.backendAvailable) return;

      const myGen = ++generationRef.current;
      abortRef.current?.abort();
      explainAbortRef.current?.abort();
      const controller = new AbortController();
      abortRef.current = controller;

      // Clear raw input & attachments immediately upon handoff
      void cleanupAllAttachmentState(attachmentsRef.current);
      setAttachments([]);
      setExtractedItems([]);
      setExtractionStage("Checking sensitive information & analyzing conversation...");

      setState((prev) => ({
        ...prev,
        draftInput: "",
        isProcessing: true,
        errorMessage: null,
        result: null,
        explanation: null,
        explainError: null,
        expiresAtMs: null,
        remainingSeconds: null,
        wipedBlank: false,
      }));

      try {
        const res = await analyzePrivately(trimmed, controller.signal);
        if (generationRef.current !== myGen) return;

        const ttlMs = (state.statusInfo?.result_ttl_seconds ?? 120) * 1000;
        const expiresAtMs = Date.now() + ttlMs;
        setExtractionStage(null);
        setState((prev) => ({
          ...prev,
          isProcessing: false,
          result: res,
          expiresAtMs,
          remainingSeconds: Math.ceil(ttlMs / 1000),
        }));
      } catch (err) {
        if (generationRef.current !== myGen) return;
        setExtractionStage(null);
        const isAbort = (err as Error).name === "AbortError";
        setState((prev) => ({
          ...prev,
          isProcessing: false,
          result: null,
          errorMessage: isAbort
            ? "Analysis cancelled and temporary input cleared."
            : (err as Error).message || "Private analysis unavailable.",
        }));
      }
    },
    [state.isProcessing, state.backendAvailable, state.statusInfo]
  );

  const submitAnalysis = useCallback(async () => {
    if (attachmentsRef.current.length > 0) {
      if (state.isProcessing || !state.backendAvailable) return;
      const myGen = ++generationRef.current;
      abortRef.current?.abort();
      const controller = new AbortController();
      abortRef.current = controller;

      setState((prev) => ({ ...prev, isProcessing: true, errorMessage: null }));
      const extracted: ExtractedAttachmentItem[] = [];
      const ocrLang = state.explainLanguage === "ta" ? "eng+tam" : "eng";
      try {
        for (const att of attachmentsRef.current) {
          if (generationRef.current !== myGen) return;
          const item = await extractAttachmentContent(att, controller.signal, setExtractionStage, ocrLang);
          extracted.push(item);
        }
        if (generationRef.current !== myGen) return;
        setExtractedItems(extracted);
        setExtractionStage(null);
        setState((prev) => ({ ...prev, isProcessing: false }));
      } catch (err) {
        if (generationRef.current !== myGen) return;
        setExtractionStage(null);
        const isAbort = (err as Error).name === "AbortError";
        setState((prev) => ({
          ...prev,
          isProcessing: false,
          errorMessage: isAbort ? "Attachment extraction cancelled." : (err as Error).message,
        }));
      } finally {
        void terminateOcrWorker();
      }
      return;
    }

    await runAnalysisOnText(state.draftInput);
  }, [state.draftInput, state.isProcessing, state.backendAvailable, state.explainLanguage, runAnalysisOnText]);

  const updateExtractedText = useCallback((attachmentId: string, text: string) => {
    setExtractedItems((prev) =>
      prev.map((item) => (item.attachmentId === attachmentId ? { ...item, extractedText: text } : item))
    );
  }, []);

  const analyzeExtractedItems = useCallback(async () => {
    const parts = [state.draftInput.trim(), ...extractedItems.map((i) => i.extractedText.trim())].filter(
      Boolean
    );
    const combined = parts.join("\n").slice(0, 20000);
    await runAnalysisOnText(combined);
  }, [state.draftInput, extractedItems, runAnalysisOnText]);

  const cancelAnalysis = useCallback(() => {
    generationRef.current += 1;
    abortRef.current?.abort();
    abortRef.current = null;
    void cleanupAllAttachmentState(attachmentsRef.current);
    setExtractionStage(null);
    setState((prev) => ({
      ...prev,
      isProcessing: false,
      errorMessage: "Request cancelled. Temporary state cleared.",
    }));
  }, []);

  const requestExplanation = useCallback(
    async (action: ShieldExplainAction = "explain", langOverride?: ShieldLanguage) => {
      if (!state.result || state.explainLoading) return;
      const myGen = generationRef.current;
      explainAbortRef.current?.abort();
      const ctrl = new AbortController();
      explainAbortRef.current = ctrl;
      const lang = langOverride ?? state.explainLanguage;

      setState((prev) => ({
        ...prev,
        explainLoading: true,
        explainError: null,
      }));

      try {
        const exp = await explainAssessmentPrivately(state.result, lang, action, ctrl.signal);
        if (generationRef.current !== myGen) return;
        setState((prev) => {
          if (!prev.result || (prev.expiresAtMs && Date.now() >= prev.expiresAtMs)) {
            return { ...prev, explainLoading: false };
          }
          return {
            ...prev,
            explainLoading: false,
            explanation: exp,
            explainError: null,
          };
        });
      } catch (err) {
        if (generationRef.current !== myGen) return;
        const isAbort = (err as Error).name === "AbortError";
        setState((prev) => ({
          ...prev,
          explainLoading: false,
          explainError: isAbort ? "Explanation cancelled." : (err as Error).message || "Explanation failed.",
        }));
      }
    },
    [state.result, state.explainLoading, state.explainLanguage]
  );

  const cancelExplanation = useCallback(() => {
    explainAbortRef.current?.abort();
    explainAbortRef.current = null;
    setState((prev) => ({ ...prev, explainLoading: false }));
  }, []);

  return {
    state,
    attachments,
    extractedItems,
    extractionStage,
    setDraftInput,
    setExplainLanguage,
    addAttachments,
    moveAttachment,
    removeAttachment,
    clearAttachments,
    updateExtractedText,
    analyzeExtractedItems,
    submitAnalysis,
    cancelAnalysis,
    requestExplanation,
    cancelExplanation,
    clearAll,
  };
}
