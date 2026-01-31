/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: ["class"],
  content: [
    './src/**/*.{js,jsx,ts,tsx}',
  ],
  theme: {
    extend: {
      colors: {
        background: '#FDFBF7',
        foreground: '#1A1A1A',
        primary: {
          DEFAULT: '#1A1A1A',
          foreground: '#FDFBF7',
        },
        secondary: {
          DEFAULT: '#F3F4F6',
          foreground: '#1A1A1A',
        },
        accent: {
          DEFAULT: '#D4AF37',
          foreground: '#FFFFFF',
        },
        muted: {
          DEFAULT: '#E5E7EB',
          foreground: '#6B7280',
        },
        border: '#E5E5E5',
        input: '#E5E5E5',
        ring: '#1A1A1A',
      },
      fontFamily: {
        heading: ['Cormorant Garamond', 'serif'],
        body: ['DM Sans', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
      borderRadius: {
        lg: '0.5rem',
        md: '0.375rem',
        sm: '0.125rem',
      },
    },
  },
  plugins: [require("tailwindcss-animate")],
}