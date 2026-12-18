/** @type {import('tailwindcss').Config} */
export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#F5F3FF",
          100: "#EDE9FE",
          400: "#A78BFA",
          500: "#7C3AED",
          600: "#6D28D9",
          700: "#5B21B6",
          800: "#4C1D95",
        },
        navy: {
          950: "#121116",
          900: "#211E29",
          800: "#292532",
          700: "#36313F",
        },
        teal: {
          300: "#C4B5FD",
          400: "#A78BFA",
          500: "#6D28D9",
          600: "#5B21B6",
        },
        violet: {
          400: "#A78BFA",
          500: "#7C3AED",
          600: "#6D28D9",
        },
        warning: "#B45309",
        urgent: "#C62828",
      },
      fontFamily: {
        sans: ["Inter", "Nirmala UI", "system-ui", "-apple-system", "Segoe UI", "Roboto", "sans-serif"],
        display: ["Manrope", "Inter", "Nirmala UI", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "Fira Code", "ui-monospace", "monospace"],
      },
    },
  },
  plugins: [],
};
