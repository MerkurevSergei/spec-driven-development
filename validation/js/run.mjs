// The rules in JavaScript for the commands in Python, see validation/javascript.py.
// A line of the input is {"text", "file"}, a line of the answer is the remarks, [[rule, text], …], and how many places each rule has read.
// A rule that does not need the whole document has `places`.
// For {"text", "descriptions": true} the answer is the descriptions with their headings.
import { readdirSync } from 'node:fs';
import { createInterface } from 'node:readline';
import { describedIn } from './description.mjs';

const folder = new URL('rules/', import.meta.url), rules = [];
for (const file of readdirSync(folder).sort()) rules.push([file.replace('.mjs', ''), await import(new URL(file, folder))]);
for await (const line of createInterface({ input: process.stdin })) {
  const { text, file, descriptions } = JSON.parse(line);
  console.log(JSON.stringify(descriptions ? describedIn(text) : {
    remarks: rules.flatMap(([id, rule]) => rule.default(text, file).map((said) => [id, said])),
    looked: Object.fromEntries(rules.map(([id, rule]) => [id, rule.places?.(text) ?? 1])),
  }));
}
