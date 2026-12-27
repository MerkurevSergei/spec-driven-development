// checks.json is written by `python -m validation.catalog`: it runs every example before the site is built.
import fs from 'node:fs';
import catalog from './checks.json' with { type: 'json' };
export const scripts = catalog.scripts;
export const english = catalog.english;
export const count = (script) => scripts[script].flatMap((g) => g.checks);
export const STEPS = ['check', 'cases', 'tests'];
// a step is marked for a whole script when every rule that is checked reaches it
export const checked = (script) => count(script).filter((c) => c.level !== 'unchecked');
export const stepsOf = (script) => STEPS.filter((step) => checked(script).every((c) => c.steps.includes(step)));
// what a script can not check: pages in overview/<language>/, readable in the repository too
export const OVERVIEW = ['document', 'types', 'methods', 'execution', 'tests', 'settings', 'project'];
export const overview = (lang, name) => {
  const [title, lead, ...body] = fs.readFileSync(new URL(`../../overview/${lang}/${name}.md`, import.meta.url), 'utf8').split('\n\n');
  return { title: title.replace(/^# /, ''), lead, body: [lead, ...body].join('\n\n') };
};
export const find = (script, id) => count(script).find((c) => c.id === id);
