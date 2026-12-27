/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#fdf8f6',
          100: '#f2e8e5',
          200: '#eaddd7',
          300: '#e0cec7',
          400: '#d2bab0',
          500: '#bfa094',
          600: '#a18073',
          700: '#846458',
          800: '#6d5248',
          900: '#5a443c',
        },
        sage: {
          50: '#f4f7f4',
          100: '#e5ece5',
          500: '#6b8e6b',
          600: '#557255',
          700: '#415741',
        }
      }
    },
  },
  plugins: [],
}

