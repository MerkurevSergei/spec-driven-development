// A paragraph stands right under the title of the document. A list or a table is not one. Pictures and comments may stand before it.
const SKIPPED = /<!--[\s\S]*?(?:-->|$)|!\[[^\]\n]*\]\([^)\n]*\)/g;
const OTHER = /^\s*(?:[|>]|#+\s|[-*+]\s|\d+[.)]\s|```|~~~)/;
export default function check(text) {
  const bare = text.replace(/^\uFEFF/, '').replace(SKIPPED, '').replace(/\[\]\([^)\n]*\)/g, ''); // «[![значок](…)](…)» too
  const lines = bare.split(/\r\n|[\r\n\u2028\u2029]/);
  let fence = '';
  const title = lines.findIndex((line) => {
    const mark = line.match(/^\s*(`{3,}|~{3,})/)?.[1];
    if (mark && (!fence || mark.startsWith(fence))) fence = fence ? '' : mark;
    return !fence && !mark && /^ {0,3}#\s+\S/.test(line);
  });
  if (title < 0) return []; // title-first says it
  const next = lines.slice(title + 1).find((line) => line.trim()) ?? '';
  return /[\p{L}\p{N}]/u.test(next) && !OTHER.test(next) ? [] : ['под заголовком нет абзаца с описанием документа'];
}
