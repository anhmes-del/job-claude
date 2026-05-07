/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      fontFamily: {
        sans: [
          "Inter",
          "ui-sans-serif",
          "system-ui",
          "-apple-system",
          "Segoe UI",
          "Roboto",
          "sans-serif",
        ],
        mono: ["JetBrains Mono", "ui-monospace", "SFMono-Regular", "monospace"],
      },
      colors: {
        // Palantir-inspired dark palette
        ink: {
          950: "#070b10",
          900: "#0b1218",
          800: "#0f1a23",
          700: "#16242f",
          600: "#1d3040",
          500: "#243a4d",
        },
        slate: {
          150: "#dde6ef",
        },
        accent: {
          DEFAULT: "#5cc8ff",
          dim: "#3aa6dd",
          warn: "#f4b400",
          danger: "#ff5b5b",
          ok: "#3ddc84",
        },
        signal: {
          high: "#3ddc84",
          mid: "#f4b400",
          low: "#ff5b5b",
        },
      },
      boxShadow: {
        glow: "0 0 0 1px rgba(92,200,255,0.15), 0 8px 24px -8px rgba(92,200,255,0.25)",
      },
    },
  },
  plugins: [],
};
