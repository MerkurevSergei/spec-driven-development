// checks.json is written by `python -m validation.catalog`: it runs every example before the site is built.
import catalog from './checks.json' with { type: 'json' };
export const scripts = catalog.scripts;
export const english = catalog.english;
export const count = (script) => scripts[script].flatMap((g) => g.checks);
export const find = (script, id) => count(script).find((c) => c.id === id);
