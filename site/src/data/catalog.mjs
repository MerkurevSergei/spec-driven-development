// checks.json is written by `python -m validation.catalog`: it runs every example before the site is built.
import fs from 'node:fs';
import catalog from './checks.json' with { type: 'json' };
export const sections = catalog.sections;
export const english = catalog.english;
export const rulesOf = (section) => section.groups.flatMap((g) => g.checks);
export const rules = sections.flatMap(rulesOf);
export const find = (id) => rules.find((c) => c.id === id);
export const withLevel = (list, level) => list.filter((c) => c.level === level).length;
export const STEPS = ['check', 'cases', 'tests'];
export const KINDS = ['object', 'algorithm', 'text'];
// what a script can not check: pages in overview/<language>/, readable in the repository too
export const OVERVIEW = ['document', 'types', 'methods', 'execution', 'algorithms', 'tests', 'settings', 'project', 'sources'];
export const overview = (lang, name) => {
  const [title, lead, ...body] = fs.readFileSync(new URL(`../../overview/${lang}/${name}.md`, import.meta.url), 'utf8').split('\n\n');
  return { title: title.replace(/^# /, ''), lead, body: [lead, ...body].join('\n\n') };
};
