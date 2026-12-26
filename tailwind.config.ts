import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        herbalife: {
          green: "#0D6E5C",
          orange: "#B35900",
          dark: "#1a1a1a",
          light: "#f5f5f5",
        },
      },
      fontFamily: {
        sans: ["var(--font-open-sans)", "Open Sans", "sans-serif"],
        heading: ["var(--font-montserrat)", "Montserrat", "sans-serif"],
      },
    },
  },
  plugins: [],
};

export default config;
