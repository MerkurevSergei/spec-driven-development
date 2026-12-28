import { createHash } from 'node:crypto';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import { OVERVIEW, overview, sections } from './src/data/catalog.mjs';
import { T } from './src/data/words.mjs';
const versionedStyles = {
  name: 'versioned-styles',
  hooks: {
    'astro:build:done': ({ dir }) => {
      const root = fileURLToPath(dir), hash = (path) => createHash('sha256').update(fs.readFileSync(path)).digest('hex').slice(0, 8);
      const versions = Object.fromEntries(fs.readdirSync(`${root}_astro`).filter((name) => name.endsWith('.css')).map((name) => [name, hash(`${root}_astro/${name}`)]));
      for (const page of fs.readdirSync(root, { recursive: true }).filter((name) => name.endsWith('.html'))) {
        const html = fs.readFileSync(root + page, 'utf8');
        fs.writeFileSync(root + page, html.replace(/(_astro\/([^"?]+\.css))"/g, (_, path, name) => `${path}?v=${versions[name]}"`));
      }
    },
  },
};
export default defineConfig({
  site: 'https://merkurevsergei.github.io', base: '/spec-driven-development',
  // A browser keeps files for 10 minutes. A constant name: after a release an old page still finds its styles.
  // The hash after `?v=`: a new page does not take the old styles.
  vite: { build: { rollupOptions: { output: { assetFileNames: '_astro/[name][extname]' } } } },
  integrations: [versionedStyles, starlight({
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
    components: { Sidebar: './src/components/Sidebar.astro' },
    // the first page of a group is the link of its heading
    sidebar: [
      { label: T.en.overview, translations: { ru: T.ru.overview }, items: [
        { label: T.en.overview, translations: { ru: T.ru.overview }, slug: 'index' },
        ...OVERVIEW.map((name) => ({ label: overview('en', name).title, translations: { ru: overview('ru', name).title }, slug: `overview/${name}` })),
      ] },
      ...sections.map((s) => ({ label: s.en.title, translations: { ru: s.ru.title }, collapsed: true, items: [
        { label: s.en.title, translations: { ru: s.ru.title }, slug: s.id },
        ...s.groups.map((g) => ({ label: g.en.title, translations: { ru: g.ru.title }, slug: `${s.id}/${g.id}`, badge: { text: String(g.checks.length), variant: 'default' } })),
      ] })),
    ],
  })],
});
