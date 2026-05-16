/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        triathlon: {
          swim: '#0ea5e9',
          bike: '#f97316',
          run: '#22c55e',
          strength: '#a855f7',
        },
      },
    },
  },
  plugins: [],
}
