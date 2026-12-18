/**
 * Environment configuration for SIM AI frontend.
 *
 * When deployed on Vercel, set VITE_API_BASE_URL to the hosted FastAPI backend
 * origin (e.g. https://sim-ai-backend.onrender.com). Leave unset for local
 * same-origin or Vite dev-proxy execution.
 */
export const API_ORIGIN: string = (
  (import.meta.env.VITE_API_BASE_URL as string | undefined) || ""
).replace(/\/+$/, "");
