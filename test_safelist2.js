const tailwindcss = require('tailwindcss');
const postcss = require('postcss');

const config = {
  content: [],
  darkMode: 'class',
  safelist: [
    'sidebar-mini',
    { pattern: /sidebar-mini/ },
    { pattern: /w-\[.*\]/ },
    { pattern: /ml-\[.*\]/ },
    { pattern: /w-.*/ },
    { pattern: /ml-.*/ },
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#f3f8f2',
          100: '#e5f0e3',
          200: '#cbdccf',
          300: '#a3c4a8',
          400: '#7ab081',
          500: '#63866a',
          600: '#4f7356',
          700: '#3c5b43',
          800: '#2e4a35',
          900: '#203a28',
          950: '#142318',
        },
      },
    },
  },
  plugins: [],
};

const css = `
@tailwind base;
@tailwind components;
@tailwind utilities;
`;

async function build() {
  const result = await postcss([tailwindcss(config)])
    .process(css, { from: undefined });
  console.log('Contains sidebar-mini:', result.css.includes('sidebar-mini'));
  console.log('Contains w-64:', result.css.includes('w-64'));
  console.log('Contains ml-64:', result.css.includes('ml-64'));
  console.log('Contains ml-[76px]:', result.css.includes('ml-[76px]'));
  console.log('Contains w-[76px]:', result.css.includes('w-[76px]'));
  console.log('Contains w-[76px] (pattern):', result.css.includes('w-[76px]'));
}

build().catch(console.error);
