import React from "react";

interface State {
  hasError: boolean;
  message: string;
}

export class ErrorBoundary extends React.Component<{ children: React.ReactNode }, State> {
  constructor(props: { children: React.ReactNode }) {
    super(props);
    this.state = { hasError: false, message: "" };
  }

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, message: error.message };
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen flex items-center justify-center p-6 bg-slate-50 dark:bg-[var(--background)]">
          <div className="max-w-md w-full rounded-2xl border border-rose-500/30 bg-white dark:bg-[var(--surface)] p-6 shadow-xl">
            <h2 className="text-lg font-semibold text-rose-500">Something went wrong</h2>
            <p className="mt-2 text-sm text-slate-600 dark:text-slate-300">{this.state.message}</p>
            <button
              onClick={() => window.location.reload()}
              className="mt-4 px-4 py-2 rounded-lg bg-[#6D28D9] text-white text-sm font-medium hover:bg-[#5B21B6]"
            >
              Reload SIM AI
            </button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
