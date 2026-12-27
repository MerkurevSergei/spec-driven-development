import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import { OVERVIEW, overview, scripts } from './src/data/catalog.mjs';
import { T } from './src/data/words.mjs';
export default defineConfig({
  site: 'https://merkurevsergei.github.io', base: '/spec-driven-development',
  integrations: [starlight({
    title: 'Strict Spec-Driven Development', logo: { src: './public/icon.svg', alt: '' }, favicon: '/icon.svg',
    // PNG for browsers without SVG tab icons, for search results and for the phone home screen
    head: [
      { tag: 'link', attrs: { rel: 'icon', type: 'image/png', sizes: '96x96', href: '/spec-driven-development/icon-96.png' } },
      { tag: 'link', attrs: { rel: 'apple-touch-icon', href: '/spec-driven-development/icon-180.png' } },
    ],
    description: 'Checks for specifications written in Markdown tables. Every check has a bad and a good example.',
    social: [{ icon: 'github', label: 'GitHub', href: 'https://github.com/MerkurevSergei/spec-driven-development' }],
    defaultLocale: 'root', locales: { root: { label: 'English', lang: 'en' }, ru: { label: 'Русский', lang: 'ru' } },
    customCss: ['@fontsource-variable/golos-text', '@fontsource-variable/jetbrains-mono', './src/styles/site.css'],
    tableOfContents: { minHeadingLevel: 2, maxHeadingLevel: 2 },
    pagination: true,
    sidebar: [
      { label: T.en.overview, translations: { ru: T.ru.overview }, items: [
        { label: T.en.start, translations: { ru: T.ru.start }, slug: 'index' },
        ...OVERVIEW.map((name) => ({ label: overview('en', name).title, translations: { ru: overview('ru', name).title }, slug: `overview/${name}` })),
      ] },
      ...Object.entries(scripts).map(([s, list]) => ({ label: T.en.names[s], translations: { ru: T.ru.names[s] }, collapsed: true, items: [
        { label: T.en.all, translations: { ru: T.ru.all }, slug: s },
        ...list.map((g) => ({ label: g.en.title, translations: { ru: g.ru.title }, slug: `${s}/${g.id}`, badge: { text: String(g.checks.length), variant: 'default' } })),
      ] })),
    ],
  })],
});
