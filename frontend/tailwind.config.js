/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'sdr-dark': '#0f172a',
        'sdr-card': '#1e293b',
        'sdr-accent': '#3b82f6',
        'sdr-green': '#22c55e',
        'sdr-orange': '#f97316',
        'sdr-purple': '#a855f7',
      }
    },
  },
  plugins: [],
}
