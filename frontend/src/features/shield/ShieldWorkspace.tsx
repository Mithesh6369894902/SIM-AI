import { ShieldExtractionReview } from "./attachments/ShieldExtractionReview";
import { ShieldClearExit } from "./components/ShieldClearExit";
import { ShieldComposer } from "./components/ShieldComposer";
import { ShieldPrivacyBanner } from "./components/ShieldPrivacyBanner";
import { ShieldPrivacyScanner } from "./components/ShieldPrivacyScanner";
import { ShieldPrivacyStatus } from "./components/ShieldPrivacyStatus";
import { ShieldSafetyResources } from "./components/ShieldSafetyResources";
import { ShieldWelcome } from "./components/ShieldWelcome";
import { useShieldEphemeralState } from "./services/shieldState";

interface ShieldWorkspaceProps {
  onExitShield: () => void;
}

export function ShieldWorkspace({ onExitShield }: ShieldWorkspaceProps) {
  const {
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
  } = useShieldEphemeralState();

  const handleEmergencyExit = () => {
    clearAll(true);
  };

  if (state.wipedBlank) {
    return (
      <div
        data-testid="shield-blank-cleared"
        className="min-h-full bg-[var(--background)] flex flex-col items-center justify-center p-6 text-center space-y-4"
      >
        <p className="text-sm text-[var(--text-secondary)]">
          Private workspace state cleared.
        </p>
        <div className="flex gap-3">
          <button
            type="button"
            onClick={() => clearAll(false)}
            className="px-4 py-2 rounded-lg border border-[var(--border)] bg-[var(--surface)] hover:bg-[var(--surface-hover)] text-xs font-medium text-[var(--text-primary)]"
          >
            Return to Shield
          </button>
          <button
            type="button"
            data-testid="shield-return-intelligence"
            onClick={onExitShield}
            className="px-4 py-2 rounded-lg bg-[#6D28D9] hover:bg-[#5B21B6] text-white text-xs font-medium"
          >
            Switch to SIM Intelligence
          </button>
        </div>
      </div>
    );
  }

  return (
    <div
      data-testid="shield-workspace"
      className="min-h-full bg-[var(--background)] text-[var(--text-primary)] p-4 sm:p-6 lg:p-8"
    >
      <div className="max-w-5xl mx-auto space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <ShieldWelcome />
          <ShieldClearExit onClearAndExit={handleEmergencyExit} />
        </div>

        <ShieldPrivacyStatus
          backendAvailable={state.backendAvailable}
          remainingSeconds={state.remainingSeconds}
        />

        <ShieldPrivacyBanner />

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5 items-start">
          <div className="lg:col-span-2 space-y-4">
            {state.result ? (
              <ShieldPrivacyScanner
                result={state.result}
                remainingSeconds={state.remainingSeconds}
                explanation={state.explanation}
                explainLoading={state.explainLoading}
                explainError={state.explainError}
                explainLanguage={state.explainLanguage}
                onChangeLanguage={setExplainLanguage}
                onRequestExplain={requestExplanation}
                onCancelExplain={cancelExplanation}
                onStartFresh={() => clearAll(false)}
              />
            ) : extractedItems.length > 0 ? (
              <ShieldExtractionReview
                items={extractedItems}
                onUpdateText={updateExtractedText}
                onAnalyzeReviewed={analyzeExtractedItems}
                onDiscard={clearAttachments}
                isProcessing={state.isProcessing}
              />
            ) : (
              <ShieldComposer
                draftInput={state.draftInput}
                attachments={attachments}
                extractionStage={extractionStage}
                onChangeDraft={setDraftInput}
                onAddAttachments={addAttachments}
                onMoveAttachment={moveAttachment}
                onRemoveAttachment={removeAttachment}
                onClearAttachments={clearAttachments}
                onSubmit={submitAnalysis}
                onCancel={cancelAnalysis}
                isProcessing={state.isProcessing}
                backendAvailable={state.backendAvailable}
                errorMessage={state.errorMessage}
              />
            )}
          </div>
          <div className="lg:col-span-1">
            <ShieldSafetyResources />
          </div>
        </div>
      </div>
    </div>
  );
}
