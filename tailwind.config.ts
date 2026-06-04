import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        slate: {
          800: "#1e293b",
          900: "#0f172a",
        },
        industrial: {
          blue: "#1d4ed8", // primary
          dark: "#1e3a8a",
        },
        safety: {
          orange: "#FF6700", // alert
        }
      },
    },
  },
  plugins: [],
};
export default config;
