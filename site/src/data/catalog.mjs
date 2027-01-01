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
// a general rule is for any document, the others are only for a specification: an entity, an external object
export const SCOPES = ['all', 'general', 'specification'];
export const scopeOf = (check) => check.kinds.includes('text') ? 'general' : 'specification';
export const inScope = (list, scope) => scope === 'all' ? list : list.filter((c) => scopeOf(c) === scope);
export const groupsIn = (section, scope) => section.groups.filter((g) => inScope(g.checks, scope).length > 0).length;
// what a script can not check: pages in overview/<language>/, readable in the repository too
// the address of a page → its files: a document is in the file with the name of its title, fmt_document-title-matches-file
const FILES = {
  document: { en: 'Document format', ru: 'Формат документа' },
  types: { en: 'Types and constraints', ru: 'Типы и ограничения' },
  methods: { en: 'Methods and expressions', ru: 'Методы и выражения' },
  execution: { en: 'Execution of rules', ru: 'Исполнение правил' },
  algorithms: { en: 'Algorithms', ru: 'Алгоритмы' },
  tests: { en: 'Test generation', ru: 'Генерация тестов' },
  settings: { en: 'Rule settings', ru: 'Настройки правил' },
  project: { en: 'Project requirements', ru: 'Требования к проекту' },
  sources: { en: 'Sources', ru: 'Источники' },
};
export const OVERVIEW = Object.keys(FILES);
export const fileOf = (lang, name) => FILES[name][lang];
// The mark of validation/ai.py under the lead: the lead is the description of the page too.
const MARK = /^(# .*\n\n(?:.+\n)*?.+)\n<!-- проверено ИИ: \w+ -->/;
export const overview = (lang, name) => {
  const [title, lead, ...body] = fs.readFileSync(new URL(`../../overview/${lang}/${fileOf(lang, name)}.md`, import.meta.url), 'utf8').replace(MARK, '$1').split('\n\n');
  return { title: title.replace(/^# /, ''), lead, body: [lead, ...body].join('\n\n') };
};
