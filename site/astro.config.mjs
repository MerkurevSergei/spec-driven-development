import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import { scripts } from './src/data/catalog.mjs';
import { T } from './src/data/words.mjs';
export default defineConfig({
  site: 'https://merkurevsergei.github.io', base: '/spec-driven-development',
  integrations: [starlight({
    title: 'Strict Spec-Driven Development', logo: { src: './public/favicon.svg', alt: '' },
    description: 'Checks for specifications written in Markdown tables. Every check has a bad and a good example.',
    social: [{ icon: 'github', label: 'GitHub', href: 'https://github.com/MerkurevSergei/spec-driven-development' }],
    defaultLocale: 'root', locales: { root: { label: 'English', lang: 'en' }, ru: { label: 'Русский', lang: 'ru' } },
    customCss: ['@fontsource-variable/golos-text', '@fontsource-variable/jetbrains-mono', './src/styles/site.css'],
    tableOfContents: { minHeadingLevel: 2, maxHeadingLevel: 2 },
    pagination: true,
    sidebar: [
      { label: T.en.overview, translations: { ru: T.ru.overview }, slug: 'index' },
      ...Object.entries(scripts).map(([s, list]) => ({ label: T.en.names[s], translations: { ru: T.ru.names[s] }, collapsed: true, items: [
        { label: T.en.all, translations: { ru: T.ru.all }, slug: s },
        ...list.map((g) => ({ label: g.en.title, translations: { ru: g.ru.title }, slug: `${s}/${g.id}`, badge: { text: String(g.checks.length), variant: 'default' } })),
      ] })),
    ],
  })],
});
