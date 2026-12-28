// The rules in JavaScript for the commands in Python, see validation/javascript.py.
// A line of the input is {"text", "file"}, a line of the answer is the remarks: [[rule, text], …].
import { readdirSync } from 'node:fs';
import { createInterface } from 'node:readline';

const folder = new URL('rules/', import.meta.url), rules = [];
for (const file of readdirSync(folder).sort()) rules.push([file.replace('.mjs', ''), (await import(new URL(file, folder))).default]);
for await (const line of createInterface({ input: process.stdin })) {
  const { text, file } = JSON.parse(line);
  console.log(JSON.stringify(rules.flatMap(([id, check]) => check(text, file).map((said) => [id, said]))));
}
