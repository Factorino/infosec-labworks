/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        // Strazh accent — an "iris" indigo, trustworthy but distinct from
        // generic SaaS blue, with a cyan-leaning highlight for active states.
        brand: {
          50: "#eef0ff",
          100: "#e0e3ff",
          200: "#c6caff",
          300: "#a3a6ff",
          400: "#827dfc",
          500: "#6a5cf5",
          600: "#5a43e8",
          700: "#4c34cd",
          800: "#3f2da5",
          900: "#372b83",
        },
        signal: {
          // cyan highlight used sparingly (online dots, focus glints)
          400: "#34d3ee",
          500: "#06b6d4",
        },
        surface: { light: "#f7f7fb", dark: "#0b0b12" },
        card: { light: "#ffffff", dark: "#14141f" },
        border: { light: "#e7e7ef", dark: "#26263a" },
      },
      fontFamily: {
        sans: ['"DM Sans"', "system-ui", "sans-serif"],
        display: ['"Sora"', "system-ui", "sans-serif"],
        mono: ['"JetBrains Mono"', "ui-monospace", "monospace"],
      },
      boxShadow: {
        glow: "0 0 0 1px rgba(106,92,245,0.25), 0 8px 30px -8px rgba(106,92,245,0.45)",
      },
      backgroundImage: {
        grid: "linear-gradient(to right, rgba(106,92,245,0.06) 1px, transparent 1px), linear-gradient(to bottom, rgba(106,92,245,0.06) 1px, transparent 1px)",
      },
    },
  },
  plugins: [],
};
