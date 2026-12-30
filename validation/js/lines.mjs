// Lines of a document. `code` is true for a block of code together with its marks.
export function linesOf(text) {
  let fence = '';
  return text.replace(/^\uFEFF/, '').split(/\r\n|[\r\n\u2028\u2029]/).map((line) => {
    const open = fence, start = open ? /^\s*(`{3,}|~{3,})/ : /^\s*(?:(?:[-*+]|\d+[.)])\s+)*(`{3,}|~{3,})/; // «- ```» in a list
    const mark = line.match(start)?.[1];
    if (mark && (!fence || mark.startsWith(fence))) fence = fence ? '' : mark;
    return { line, code: Boolean(open || mark) };
  });
}
