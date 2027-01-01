// The rules in JavaScript for the commands in Python, see validation/javascript.py.
// A rule is a file of rules/ with its name. Each has check(page) → { places, remarks }, the same as the rules in Python, see validation/page.py.
// A line of the input is a page, {"text", "file", "plain"}, a line of the answer is {rule: {"places", "remarks"}}.
// For {"text", "descriptions": true} the answer is the descriptions with their headings.
import { readdirSync } from 'node:fs';
import { createInterface } from 'node:readline';
import { describedIn } from './description.mjs';

const folder = new URL('rules/', import.meta.url), rules = [];
for (const file of readdirSync(folder).sort()) rules.push([file.replace('.mjs', ''), await import(new URL(file, folder))]);
for await (const line of createInterface({ input: process.stdin })) {
  const page = JSON.parse(line);
  const answer = page.descriptions ? describedIn(page.text, page.plain) : Object.fromEntries(rules.map(([id, rule]) => [id, rule.default(page)]));
  console.log(JSON.stringify(answer));
}
