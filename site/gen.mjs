// Writes the pages of the site, in English and in Russian, from the catalog of checks.
import fs from 'node:fs';
import { OVERVIEW, fileOf, overview, rules, rulesOf, sections, withLevel } from './src/data/catalog.mjs';
import { T } from './src/data/words.mjs';

// the scripts run on the site too: `python -m validation.catalog.pack` puts them into this folder
const python = 'public/python';
if (!fs.existsSync(`${python}/scripts.zip`)) throw new Error(`run: python -m validation.catalog.pack site/${python}`);
for (const file of ['pyodide.mjs', 'pyodide.asm.mjs', 'pyodide.asm.wasm', 'python_stdlib.zip', 'pyodide-lock.json']) fs.cpSync(`node_modules/pyodide/${file}`, `${python}/pyodide/${file}`);
fs.copyFileSync('src/browser/worker.mjs', `${python}/worker.mjs`);

const docs = 'src/content/docs';
const escape = (s) => s.replace(/[<>{}]/g, (c) => ({ '<': '&lt;', '>': '&gt;', '{': '&#123;', '}': '&#125;' })[c]);

function page(path, front, components, body) {
  const file = `${docs}/${path}.mdx`, up = '../'.repeat(path.split('/').length + 1);
  fs.mkdirSync(file.slice(0, file.lastIndexOf('/')), { recursive: true });
  const header = Object.entries(front).map(([key, value]) => `${key}: ${JSON.stringify(value)}`).join('\n');
  const imports = components.map((name) => `import ${name} from '${up}components/${name}.astro';`).join('\n');
  if (/\bundefined\b/.test(header + body)) throw new Error(`${path}: a field of the catalog has no text`);
  fs.writeFileSync(file, `---\n${header}\n---\n${imports}\n\n${body}\n`);
}

fs.rmSync(docs, { recursive: true, force: true });
const home = 'https://merkurevsergei.github.io/spec-driven-development/';
for (const lang of ['en', 'ru']) {
  const t = T[lang], root = lang === 'ru' ? 'ru/' : '';
  for (const name of OVERVIEW) {
    const { title, lead, body } = overview(lang, name);
    // in the repository a link leads to a file, on the site to a page
    const links = OVERVIEW.reduce((text, page) => text.replaceAll(`](${fileOf(lang, page).replaceAll(' ', '%20')}.md`, `](../${page}/`), body.replaceAll(home, '/spec-driven-development/'));
    fs.mkdirSync(`${docs}/${root}overview`, { recursive: true });
    fs.writeFileSync(`${docs}/${root}overview/${name}.md`, `---\ntitle: ${JSON.stringify(title)}\ndescription: ${JSON.stringify(lead)}\n---\n\n${links}`);
  }
  page(`${root}index`, { title: t.title, description: t.description(rules.length), tableOfContents: false }, ['Home', 'Shown'],
    [t.lead(rules.length, withLevel(rules, 'unchecked')), t.guide, t.russianOnly, `<Shown lang="${lang}" />`, `<Home lang="${lang}" />`].filter(Boolean).join('\n\n'));
  for (const section of sections) {
    const all = rulesOf(section), { title, purpose } = section[lang];
    const levels = Object.fromEntries(['error', 'question', 'unchecked'].map((level) => [level, withLevel(all, level)]));
    page(`${root}${section.id}/index`, { title, description: purpose, tableOfContents: false }, ['Groups', 'Filter', 'Shown', 'Legend'], [
      `${purpose} ${t.count(all.length, section.groups.length, levels.unchecked)}`,
      t.levels,
      t.card,
      `<Filter total={${all.length}} levels={${JSON.stringify(levels)}} lang="${lang}" />`,
      `<Shown section="${section.id}" lang="${lang}" />`,
      `<Legend lang="${lang}" />`,
      `<Groups section="${section.id}" lang="${lang}" />`,
    ].join('\n\n'));
    for (const group of section.groups) {
      const checks = group.checks.map((c) => {
        const must = c[lang].requirement;
        const check = must ? `<Check id="${c.id}" lang="${lang}">\n\n${must.replaceAll(home, '/spec-driven-development/')}\n\n</Check>` : `<Check id="${c.id}" lang="${lang}" />`;
        return `## ${escape(c[lang].title)}\n\n${check}`;
      });
      page(`${root}${section.id}/${group.id}`, { title: group[lang].title, description: `${title}: ${group[lang].purpose}` }, ['Check', 'Shown'],
        [group[lang].purpose, `<Shown section="${section.id}" group="${group.id}" lang="${lang}" />`, ...checks].join('\n\n'));
    }
  }
}
