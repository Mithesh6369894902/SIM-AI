/**
 * Environment configuration for SIM AI frontend.
 *
 * When deployed on Vercel with the same-origin /api/:path* rewrite, leave
 * VITE_API_BASE_URL unset so requests use first-party /api/* URLs and
 * host-only HttpOnly cookies.
 */
export const API_ORIGIN: string = (
  (import.meta.env.VITE_API_BASE_URL as string | undefined) || ""
).replace(/\/+$/, "");

export const DEPLOYMENT_MODE: string = (
  (import.meta.env.VITE_SIM_DEPLOYMENT_MODE as string | undefined) || ""
)
  .trim()
  .toLowerCase();

/**
 * Explicit hosted-deployment check independent of API_ORIGIN so SIM Shield
 * always stays 100% browser-local even when using Vercel's same-origin /api proxy.
 */
export const IS_HOSTED_DEPLOYMENT: boolean =
  DEPLOYMENT_MODE === "cloud" ||
  Boolean(API_ORIGIN) ||
  (typeof window !== "undefined" &&
    window.location.hostname !== "localhost" &&
    window.location.hostname !== "127.0.0.1");
