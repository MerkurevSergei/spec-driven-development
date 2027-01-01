import { linesOf } from './lines.mjs';

// Pictures, comments, addresses of links, «[город]: /city», and a line of links, «[English](README.md)», may stand before a description.
// Code stays as it is: «<!--» inside it is an example.
const SKIPPED = /^[ \t]*(?:(?:[-*+]|\d+[.)])[ \t]+)*(`{3,}|~{3,})[^`\n]*\n[\s\S]*?(?:^[ \t]*\1[`~]*[ \t\r]*$|(?![\s\S]))|`[^`\n]+`|<!--[\s\S]*?(?:-->|(?![\s\S]))|!\[[^\]\n]*\]\([^)\n]*\)|^ {0,3}\[[^\]\n]+\]:[ \t]*\S+(?:[ \t]+(?:"[^"\n]*"|'[^'\n]*'|\([^)\n]*\)))?[ \t]*$/gm;
const BREAK = '\uE000';
const LINKS = /^\s*(?:\[[^\]\n]+\]\([^)\n]*\)[\s·,|/]*)+$/;
const OTHER = /^(?: {4}|\t)|^\s*(?:[|>]|#+\s|[-*+]\s|\d+[.)]\s|```|~~~|(?:-{3,}|\*{3,}|_{3,})\s*$)/; // a block of code, a list, a table or a line «---» is not a paragraph

// The sections of an object. One is enough: a document that misses the others is still about an object.
// «Методы» and «Типы и перечисления» are not here: any text can have such a section.
const SECTIONS = ['Реквизиты и инварианты', 'Техническое соответствие'];
// plain: the one who asks knows that it is an ordinary text, whatever headings it has.
export const isObject = (headings, plain = false) => !plain && headings.some(({ level, title }) => level === 2 && SECTIONS.includes(title));

// The place of a description: what kind of heading it stands under. `section` is a part of an object, its name is from the standard.
// Headings without nested ones are not here: the paragraph is the start of the text of the section, not a description.
export function describedIn(text, plain) {
  const headings = headingsOf(text), inObject = isObject(headings, plain);
  let section = '';
  return headings.flatMap((heading, i) => {
    const { level, title } = heading;
    if (level === 2) section = title;
    const end = headings.findIndex((one, n) => n > i && one.level <= level), nested = headings.slice(i + 1, end < 0 ? undefined : end);
    const kind = level === 1 ? 'document'
      : inObject && level === 3 && section === 'Методы' ? 'method'
      : inObject && level === 3 && section === 'Типы и перечисления' ? 'type'
      : nested.length ? (inObject ? 'section' : 'part') : '';
    return kind ? [{ ...heading, kind, nested: nested.map((one) => one.title) }] : [];
  });
}

// Headings with the paragraph right under each one: [{ level, title, description, end }]. No paragraph — ''. `end`: the number of its last line.
export function headingsOf(text) {
  // A skipped line leaves the sign BREAK, so that the lines keep their numbers.
  const kept = text.replaceAll(BREAK, '').replace(SKIPPED, (one, fence) => fence || one[0] === '`' ? one : one.replace(/\r\n|[\r\n\u2028\u2029]|[^]/g, (sign) => /[\r\n\u2028\u2029]/.test(sign) ? BREAK : ''));
  let number = 0;
  const lines = linesOf(kept.replace(/\[\]\([^)\n]*\)/g, '')).map(({ line, code }) => { // «[![значок](…)](…)» too
    number += line.split(BREAK).length;
    return { line: line.replaceAll(BREAK, ''), code, number };
  });
  return lines.flatMap(({ line, code }, i) => {
    const [, signs, title] = (!code && line.match(/^ {0,3}(#+)\s+(\S.*)$/)) || [];
    if (!title) return [];
    const start = lines.findIndex((one, n) => n > i && one.line.trim() && !LINKS.test(one.line)), below = start < 0 ? [] : lines.slice(start);
    const end = below.findIndex((one) => !one.line.trim() || OTHER.test(one.line));
    const own = below.slice(0, end < 0 ? undefined : end), paragraph = own.map((one) => one.line.trim()).join(' ');
    return [{ level: signs.length, title: title.trim(), description: /[\p{L}\p{N}]/u.test(paragraph) ? paragraph : '', end: own.at(-1)?.number ?? 0 }];
  });
}
