/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        obsidian: {
          950: "#06090F",
          900: "#0B0F19",
          850: "#111827",
          800: "#1E293B",
          700: "#334155",
        },
        aura: {
          violet: "#8B5CF6",
          purple: "#7C3AED",
          cyan: "#06B6D4",
          teal: "#14B8A6",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
      boxShadow: {
        "obsidian-glow": "0 0 25px -5px rgba(139, 92, 246, 0.35)",
        "cyan-glow": "0 0 25px -5px rgba(6, 182, 212, 0.35)",
      },
    },
  },
  plugins: [],
}
