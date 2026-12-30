import { linesOf } from './lines.mjs';

// Pictures, comments and a line of links, «[English](README.md)», may stand before a description.
const SKIPPED = /<!--[\s\S]*?(?:-->|$)|!\[[^\]\n]*\]\([^)\n]*\)/g;
const LINKS = /^\s*(?:\[[^\]\n]+\]\([^)\n]*\)[\s·,|/]*)+$/;
const OTHER = /^\s*(?:[|>]|#+\s|[-*+]\s|\d+[.)]\s|```|~~~)/; // a list or a table is not a paragraph

// Headings with the first line of the paragraph right under each one: [{ level, title, description }]. No paragraph — ''.
export function headingsOf(text) {
  const lines = linesOf(text.replace(SKIPPED, '').replace(/\[\]\([^)\n]*\)/g, '')); // «[![значок](…)](…)» too
  return lines.flatMap(({ line, code }, i) => {
    const [, signs, title] = (!code && line.match(/^ {0,3}(#+)\s+(\S.*)$/)) || [];
    if (!title) return [];
    const next = lines.slice(i + 1).find((one) => one.line.trim() && !LINKS.test(one.line))?.line ?? '';
    return [{ level: signs.length, title: title.trim(), description: /[\p{L}\p{N}]/u.test(next) && !OTHER.test(next) ? next.trim() : '' }];
  });
}
