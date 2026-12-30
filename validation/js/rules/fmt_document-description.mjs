import { linesOf } from '../lines.mjs';

// A paragraph stands right under the title of the document. A list or a table is not one.
// Pictures, comments and a line of links, «[English](README.md)», may stand before it.
const SKIPPED = /<!--[\s\S]*?(?:-->|$)|!\[[^\]\n]*\]\([^)\n]*\)/g;
const LINKS = /^\s*(?:\[[^\]\n]+\]\([^)\n]*\)[\s·,|/]*)+$/;
const OTHER = /^\s*(?:[|>]|#+\s|[-*+]\s|\d+[.)]\s|```|~~~)/;
export default function check(text) {
  const bare = text.replace(SKIPPED, '').replace(/\[\]\([^)\n]*\)/g, ''); // «[![значок](…)](…)» too
  const lines = linesOf(bare), title = lines.findIndex(({ line, code }) => !code && /^ {0,3}#\s+\S/.test(line));
  if (title < 0) return []; // fmt_document-starts-with-title says it
  const next = lines.slice(title + 1).find(({ line }) => line.trim() && !LINKS.test(line))?.line ?? '';
  return /[\p{L}\p{N}]/u.test(next) && !OTHER.test(next) ? [] : ['под заголовком нет абзаца с описанием документа'];
}
