// checks.json is written by `python -m validation.catalog`: it runs every example before the site is built.
import catalog from './checks.json' with { type: 'json' };
export const scripts = catalog.scripts;
export const english = catalog.english;
export const count = (script) => scripts[script].flatMap((g) => g.checks);
export const STEPS = ['check', 'cases', 'tests'];
// a step is marked for a whole script when every check of the script reaches it
export const stepsOf = (script) => STEPS.filter((step) => count(script).every((c) => c.steps.includes(step)));
export const find = (script, id) => count(script).find((c) => c.id === id);
