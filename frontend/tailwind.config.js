/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{vue,ts}'],
  theme: {
    extend: {
      colors: { ink: '#09090B', panel: '#121215', line: '#27272A', emerald: '#10B981', slate: '#64748B', amber: '#F59E0B' },
      fontFamily: { sans: ['Inter', 'ui-sans-serif', 'system-ui'] },
    },
  },
  plugins: [],
}
