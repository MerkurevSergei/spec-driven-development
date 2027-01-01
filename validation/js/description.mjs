import { linesOf } from './lines.mjs';

// Pictures, comments, addresses of links, «[город]: /city», and a line of links, «[English](README.md)», may stand before a description.
const SKIPPED = /<!--[\s\S]*?(?:-->|(?![\s\S]))|!\[[^\]\n]*\]\([^)\n]*\)|^ {0,3}\[[^\]\n]+\]:[ \t]*\S+(?:[ \t]+(?:"[^"\n]*"|'[^'\n]*'|\([^)\n]*\)))?[ \t]*$/gm;
const LINKS = /^\s*(?:\[[^\]\n]+\]\([^)\n]*\)[\s·,|/]*)+$/;
const OTHER = /^(?: {4}|\t)|^\s*(?:[|>]|#+\s|[-*+]\s|\d+[.)]\s|```|~~~|(?:-{3,}|\*{3,}|_{3,})\s*$)/; // a block of code, a list, a table or a line «---» is not a paragraph

// The sections of an object. One is enough: a document that misses the others is still about an object.
// «Методы» and «Типы и перечисления» are not here: any text can have such a section.
const SECTIONS = ['Реквизиты и инварианты', 'Техническое соответствие'];
export const isObject = (headings) => headings.some(({ level, title }) => level === 2 && SECTIONS.includes(title));

// Headings with the paragraph right under each one: [{ level, title, description }]. No paragraph — ''.
export function headingsOf(text) {
  const lines = linesOf(text.replace(SKIPPED, '').replace(/\[\]\([^)\n]*\)/g, '')); // «[![значок](…)](…)» too
  return lines.flatMap(({ line, code }, i) => {
    const [, signs, title] = (!code && line.match(/^ {0,3}(#+)\s+(\S.*)$/)) || [];
    if (!title) return [];
    const start = lines.findIndex((one, n) => n > i && one.line.trim() && !LINKS.test(one.line)), below = start < 0 ? [] : lines.slice(start);
    const end = below.findIndex((one) => !one.line.trim() || OTHER.test(one.line));
    const paragraph = below.slice(0, end < 0 ? undefined : end).map((one) => one.line.trim()).join(' ');
    return [{ level: signs.length, title: title.trim(), description: /[\p{L}\p{N}]/u.test(paragraph) ? paragraph : '' }];
  });
}
