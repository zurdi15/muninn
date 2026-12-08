/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{vue,ts}'],
  theme: {
    extend: {
      colors: { ink: '#0D0D0E', panel: '#141416', line: '#2A211C', brand: '#E85D1A', 'brand-soft': '#F59E42' },
      fontFamily: { sans: ['Inter', 'ui-sans-serif', 'system-ui'] },
    },
  },
  plugins: [],
}
