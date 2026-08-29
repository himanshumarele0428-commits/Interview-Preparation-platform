export default {
  content: [
    './index.html',
    './src/**/*.{js,ts,jsx,tsx}',
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          bg: '#0b1120',
          surface: '#111a2e',
          card: '#141f38',
          border: '#24304d',
        },
        tech: {
          javascript: '#f7df1e',
          typescript: '#3178c6',
          playwright: '#2ead33',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'Segoe UI', 'sans-serif'],
        mono: ['ui-monospace', 'SFMono-Regular', 'Menlo', 'monospace'],
      },
      boxShadow: {
        glow: '0 0 0 1px rgba(99, 102, 241, 0.35), 0 8px 30px rgba(0,0,0,0.35)',
      },
    },
  },
  plugins: [],
}
