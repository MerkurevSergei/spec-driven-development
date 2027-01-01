// checks.json is written by `python -m validation.catalog`: it runs every example and checks every text before the site is built.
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
// the address of a page of the overview → its files: a document is in the file with the name of its title, fmt_document-title-matches-file
const FILES = {
  '': { en: 'Specification checks and test generation', ru: 'Проверка спецификаций и генерация тестов' },
  document: { en: 'Document format', ru: 'Формат документа' },
  types: { en: 'Types and constraints', ru: 'Типы и ограничения' },
  methods: { en: 'Methods and expressions', ru: 'Методы и выражения' },
  execution: { en: 'Execution of rules', ru: 'Исполнение правил' },
  algorithms: { en: 'Algorithms', ru: 'Алгоритмы' },
  tests: { en: 'Test generation', ru: 'Генерация тестов' },
  settings: { en: 'Rule settings', ru: 'Настройки правил' },
  project: { en: 'Project requirements', ru: 'Требования к проекту' },
  sources: { en: 'Sources', ru: 'Источники' },
  state: { en: 'Check of the standard', ru: 'Проверка текстов стандарта' },
};
export const OVERVIEW = Object.keys(FILES).filter(Boolean);
export const fileOf = (lang, name) => FILES[name][lang];
// What the check says about every text of the standard, see validation/catalog/own.py. `slug` is the address on the site.
const slugOf = (lang, { kind, path, address }) => {
  if (kind === 'guide') return;
  const name = kind === 'overview' && Object.keys(FILES).find((one) => `${fileOf(lang, one)}.md` === path);
  if (name === undefined) throw new Error(`${path}: name its address in FILES of catalog.mjs`);
  return [lang === 'ru' && 'ru', name === false ? address : name && `overview/${name}`].filter(Boolean).join('/');
};
export const pages = Object.fromEntries(Object.entries(catalog.pages).map(([lang, list]) => [lang, list.map((page) => ({ ...page, slug: slugOf(lang, page), title: page.path.replace(/^.*\/|\.md$/g, '') }))]));
export const pageAt = (slug) => Object.entries(pages).flatMap(([lang, list]) => list.map((page) => ({ lang, ...page }))).find((page) => page.slug === slug);
export const urlOf = (slug) => `/spec-driven-development/${slug}${slug && '/'}`;
export const hrefOf = (lang, id) => {
  const [section, group] = sections.flatMap((s) => s.groups.map((g) => [s, g])).find(([, g]) => g.checks.some((c) => c.id === id));
  return `${urlOf(`${lang === 'ru' ? 'ru/' : ''}${section.id}/${group.id}`)}#${id}`;
};
// On how many pages a general rule is checked. A rule for a specification is not for the pages of the site.
export const useOf = (lang, rule) => {
  const checked = pages[lang].filter((page) => !page.skipped);
  return scopeOf(rule) === 'general' ? { on: checked.filter((page) => page.on.includes(rule.id)).length, of: checked.length } : undefined;
};
// The mark of validation/ai.py under the lead: the lead is the description of the page too.
const MARK = /^(# .*\n\n(?:.+\n)*?.+)\n<!-- проверено ИИ: \w+ -->/;
export const overview = (lang, name) => {
  const { text } = pages[lang].find((page) => page.path === `${fileOf(lang, name)}.md`);
  const [title, lead, ...body] = text.replace(MARK, '$1').trimEnd().split('\n\n');
  return { title: title.replace(/^# /, ''), lead, body: [lead, ...body].join('\n\n') };
};
