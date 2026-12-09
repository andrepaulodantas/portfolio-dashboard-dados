import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./lib/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["var(--font-sans)", "ui-sans-serif", "system-ui", "sans-serif"],
        display: ["var(--font-display)", "Georgia", "serif"],
      },
      colors: {
        ink: "#1a2822",
        moss: "#14352b",
        forest: "#1f6b4a",
        cream: "#f4efe4",
        paper: "#fffdf8",
        line: "#e4d8c4",
        brass: "#a56b22",
      },
    },
  },
  plugins: [],
};

export default config;
