import type { Config } from "tailwindcss";

// Colours are replaced, not extended: the default palette (indigo, purple, slate...) does not exist here.
// Values come from src/styles/tokens.css, which is generated from branding/tokens.json.
const token = (name: string) => `rgb(var(--c-${name}) / <alpha-value>)`;

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  future: { hoverOnlyWhenSupported: true },
  theme: {
    colors: {
      transparent: "transparent",
      current: "currentColor",
      viewer: token("viewer"),
      paper: token("paper"),
      surface: token("surface"),
      raised: token("raised"),
      ink: token("ink"),
      secondary: token("secondary"),
      muted: token("muted"),
      signal: token("signal"),
      omitted: token("omitted"),
      danger: token("danger"),
      confirm: token("confirm"),
      "on-signal": token("on-signal"),
      "on-viewer": token("on-viewer"),
      "on-viewer-secondary": token("on-viewer-secondary"),
    },
    borderRadius: {
      none: "0",
      badge: "4px",
      control: "8px",
      card: "12px",
      panel: "16px",
      full: "9999px",
    },
    boxShadow: {
      none: "none",
    },
    fontFamily: {
      sans: ['-apple-system', "BlinkMacSystemFont", '"SF Pro Text"', "system-ui", "sans-serif"],
      mono: ['"JetBrains Mono"', "ui-monospace", "SFMono-Regular", "Menlo", "monospace"],
    },
    fontSize: {
      xs: ["12px", "16px"],
      sm: ["14px", "20px"],
      base: ["15px", "22px"],
      lg: ["18px", "26px"],
      xl: ["22px", "28px"],
      "2xl": ["28px", "32px"],
    },
    extend: {
      borderColor: { DEFAULT: "rgb(var(--c-ink) / 0.08)" },
      animation: { enter: "enter 150ms ease-out" },
      keyframes: { enter: { from: { opacity: "0.3" }, to: { opacity: "1" } } },
    },
  },
  plugins: [],
} satisfies Config;
