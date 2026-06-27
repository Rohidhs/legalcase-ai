import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#14213D",        // primary heading / text — deep navy-ink
        paper: "#F8F6F1",      // warm legal-paper background, not stark white
        slate: {
          DEFAULT: "#5B6B79",
          light: "#8A97A3",
        },
        line: "#DDD8CC",       // hairline dividers, evokes ruled paper
        seal: "#9C6B30",       // muted gold accent — used sparingly, like a wax seal / stamp
        success: "#2F7A5C",
        danger: "#B3402F",
        surface: "#FFFFFF",
      },
      fontFamily: {
        display: ["var(--font-display)", "Georgia", "serif"],
        body: ["var(--font-body)", "system-ui", "sans-serif"],
        mono: ["var(--font-mono)", "monospace"],
      },
      backgroundImage: {
        "ledger-lines":
          "repeating-linear-gradient(to bottom, transparent 0, transparent 27px, rgba(20,33,61,0.05) 28px)",
      },
      boxShadow: {
        card: "0 1px 2px rgba(20,33,61,0.04), 0 4px 16px rgba(20,33,61,0.06)",
        stamp: "0 2px 0 rgba(156,107,48,0.4)",
      },
      borderRadius: {
        card: "10px",
      },
    },
  },
  plugins: [],
};

export default config;
