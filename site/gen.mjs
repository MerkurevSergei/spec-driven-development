// Writes the pages of the site, in English and in Russian, from the catalog of checks.
import fs from 'node:fs';
import { OVERVIEW, checked, count, overview, scripts, stepsOf } from './src/data/catalog.mjs';
import { T } from './src/data/words.mjs';

const docs = 'src/content/docs';
const total = Object.keys(scripts).flatMap(count).length, unchecked = total - Object.keys(scripts).flatMap(checked).length;
const escape = (s) => s.replace(/[<>{}]/g, (c) => ({ '<': '&lt;', '>': '&gt;', '{': '&#123;', '}': '&#125;' })[c]);

function page(path, front, components, body) {
  const file = `${docs}/${path}.mdx`, up = '../'.repeat(path.split('/').length + 1);
  fs.mkdirSync(file.slice(0, file.lastIndexOf('/')), { recursive: true });
  const header = Object.entries(front).map(([key, value]) => `${key}: ${JSON.stringify(value)}`).join('\n');
  const imports = components.map((name) => `import ${name} from '${up}components/${name}.astro';`).join('\n');
  fs.writeFileSync(file, `---\n${header}\n---\n${imports}\n\n${body}\n`);
}

fs.rmSync(docs, { recursive: true, force: true });
const home = 'https://merkurevsergei.github.io/spec-driven-development/';
for (const lang of ['en', 'ru']) {
  const t = T[lang], root = lang === 'ru' ? 'ru/' : '';
  for (const name of OVERVIEW) {
    const { title, lead, body } = overview(lang, name);
    // in the repository a link leads to a file, on the site to a page
    const links = body.replaceAll(home, '/spec-driven-development/').replace(/\]\((\w+)\.md/g, '](../$1/');
    fs.mkdirSync(`${docs}/${root}overview`, { recursive: true });
    fs.writeFileSync(`${docs}/${root}overview/${name}.md`, `---\ntitle: ${JSON.stringify(title)}\ndescription: ${JSON.stringify(lead)}\n---\n\n${links}`);
  }
  page(`${root}index`, { title: t.title, description: t.description(total), tableOfContents: false }, ['Home'],
    [t.lead(total, unchecked), t.guide, t.russianOnly, `<Home lang="${lang}" />`].filter(Boolean).join('\n\n'));
  for (const [script, groups] of Object.entries(scripts)) {
    const all = count(script), errors = all.filter((c) => c.level === 'error').length, questions = all.filter((c) => c.level === 'question').length;
    const check = all.filter((c) => c.foundBy === 'check').length, cases = all.filter((c) => c.foundBy === 'cases').length, none = all.length - errors - questions;
    page(`${root}${script}/index`, { title: t.names[script], description: t.intro[script], tableOfContents: false }, ['Groups', 'Filter', 'Steps'], [
      `${t.intro[script]} ${t.count(all.length, groups.length, none)}`,
      script === 'object' ? t.levelsObject : script === 'wording' ? `${t.levels} ${t.levelsWording}` : t.levels,
      `${t.stepsNote} ${cases ? t.stepsFound : ''}`,
      `<Steps steps={${JSON.stringify(stepsOf(script))}} lang="${lang}" />`,
      `<Filter total={${all.length}} errors={${errors}} questions={${questions}} check={${check}} cases={${cases}} unchecked={${none}} lang="${lang}" />`,
      `<Groups script="${script}" lang="${lang}" />`,
    ].join('\n\n'));
    for (const group of groups) {
      const checks = group.checks.map((c) => `## ${escape(c[lang].title)}\n\n<Check script="${script}" id="${c.id}" lang="${lang}" />`);
      page(`${root}${script}/${group.id}`, { title: group[lang].title, description: `${t.names[script]}: ${group[lang].ask}` }, ['Check'],
        [group[lang].ask, ...checks].join('\n\n'));
    }
  }
}
