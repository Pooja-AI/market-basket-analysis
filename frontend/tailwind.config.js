/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        paper: '#EDEAE0',
        paper2: '#E3DFD1',
        ink: '#1E1E1A',
        inksoft: '#5B5848',
        register: '#2F6F4E',
        registersoft: '#DCE9E1',
        amber: '#C97A2B',
        ambersoft: '#F3E3D1',
        rule: '#C9C4B4',
      },
      fontFamily: {
        display: ['"Space Grotesk"', 'sans-serif'],
        mono: ['"IBM Plex Mono"', 'monospace'],
      },
    },
  },
  plugins: [],
}
