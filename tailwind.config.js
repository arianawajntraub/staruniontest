/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./index.html",
    "./404.html",
    "./limpieza-industrial/index.html",
    "./oficinas-corporativas/index.html",
    "./universidades-y-clubes/index.html",
    "./consorcios/index.html",
    "./clinicas-y-hospitales/index.html",
    "./limpieza-en-altura/index.html",
    "./servicios-especiales/index.html",
    "./grandes-superficies/index.html",
    "./cobertura-y-operaciones-multi-sede/index.html",
    "./cobertura-regional-unificada/index.html",
    "./buenos-aires-amba/index.html",
    "./bahia-blanca/index.html",
    "./neuquen-vaca-muerta/index.html",
    "./trelew/index.html",
    "./puerto-madryn/index.html",
    "./la-empresa/index.html",
    "./certificacion-iso/index.html",
    "./licitaciones-y-pliegos/index.html",
    "./cotizar/index.html",
    "./postulaciones/index.html",
    "./privacidad/index.html",
    "./enlaces/index.html",
    "./assets/js/starunion-b2b.js"
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ['"Open Sans"', 'sans-serif'],
        heading: ['"Open Sans"', 'sans-serif'],
        display: ['"Open Sans"', 'sans-serif']
      },
      colors: {
        brand: {
          DEFAULT: '#03582d',
          dark: '#024121',
          light: '#047a3e',
          deep: '#133522'
        },
        accent: {
          DEFAULT: '#ffcc29',
          hover: '#e5b622'
        },
        neutral: {
          custom: '#676b67',
          dark: '#111827',
          light: '#ffffff'
        }
      }
    }
  },
  plugins: []
};
