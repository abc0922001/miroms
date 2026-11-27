/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./generate_tw_focus.py"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        "mi-orange": "#ff6900",
        "mi-black": "#191919",
      },
      fontFamily: {
        sans: ['"Plus Jakarta Sans"', "system-ui", "-apple-system", "sans-serif"],
        mono: ['"JetBrains Mono"', "monospace"],
      },
    },
  },
  plugins: [],
};
