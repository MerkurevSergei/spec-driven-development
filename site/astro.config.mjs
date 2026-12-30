import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import { OVERVIEW, overview, sections } from './src/data/catalog.mjs';
import { T } from './src/data/words.mjs';
export default defineConfig({
  site: 'https://merkurevsergei.github.io', base: '/spec-driven-development',
  // A browser keeps a page for 10 minutes. With its styles inside, an old page looks right even after a release.
  build: { inlineStylesheets: 'always' },
  // The fonts are outside of the pages, so their names have no hash.
  vite: { build: { rollupOptions: { output: { assetFileNames: '_astro/[name][extname]' } } } },
  integrations: [starlight({
    title: 'Strict Spec-Driven Development', logo: { src: './public/icon.svg', alt: '' }, favicon: '/icon.svg',
    // PNG for browsers without SVG tab icons, for search results and for the phone home screen
    head: [
      // which rules to show: the address is stronger than the last choice, see Sidebar.astro
      { tag: 'script', content: "try{const a=new URLSearchParams(location.search).get('rules'),r=a||localStorage.getItem('rules');if(a)localStorage.setItem('rules',a);if(r==='general'||r==='specification'){document.documentElement.dataset.rules=r;if(!a){const u=new URL(location.href);u.searchParams.set('rules',r);history.replaceState(history.state,'',u)}}}catch{}" },
      { tag: 'link', attrs: { rel: 'icon', type: 'image/png', sizes: '96x96', href: '/spec-driven-development/icon-96.png' } },
      { tag: 'link', attrs: { rel: 'apple-touch-icon', href: '/spec-driven-development/icon-180.png' } },
    ],
    description: 'Checks for specifications written in Markdown tables. Every check has a bad and a good example.',
    social: [{ icon: 'github', label: 'GitHub', href: 'https://github.com/MerkurevSergei/spec-driven-development' }],
    defaultLocale: 'root', locales: { root: { label: 'English', lang: 'en' }, ru: { label: 'Русский', lang: 'ru' } },
    customCss: ['@fontsource-variable/golos-text', '@fontsource-variable/jetbrains-mono', './src/styles/site.css'],
    tableOfContents: { minHeadingLevel: 2, maxHeadingLevel: 2 },
    pagination: true,
    components: { Sidebar: './src/components/Sidebar.astro' },
    // the first page of a group is the link of its heading
    sidebar: [
      { label: T.en.overview, translations: { ru: T.ru.overview }, items: [
        { label: T.en.overview, translations: { ru: T.ru.overview }, slug: 'index' },
        ...OVERVIEW.map((name) => ({ label: overview('en', name).title, translations: { ru: overview('ru', name).title }, slug: `overview/${name}` })),
      ] },
      ...sections.map((s) => ({ label: s.en.title, translations: { ru: s.ru.title }, collapsed: true, items: [
        { label: s.en.title, translations: { ru: s.ru.title }, slug: s.id },
        ...s.groups.map((g) => ({ label: g.en.title, translations: { ru: g.ru.title }, slug: `${s.id}/${g.id}` })),
      ] })),
    ],
  })],
});
