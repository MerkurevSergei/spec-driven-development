// Lines of a document. `code` is true for a block of code together with its marks. The same as `code_in` in validation/markdown.py:
// both are checked with validation/tests/code.json.
const OPENS = /^\s*(?:(?:[-*+]|\d+[.)])\s+)*(`{3,}|~{3,})[^`]*$/; // «- ```» in a list too
const ITEM = /^\s*(?:(?:[-*+]|\d+[.)])\s+)+/;

export function linesOf(text) {
  // fence: the signs that have opened the block. end: a line with a smaller indent ends it. item: the indent of the text in the last item of a list.
  let fence = '', end = 0, item = 0, comment = false;
  return text.replace(/^\uFEFF/, '').split(/\r\n|[\r\n\u2028\u2029]/).map((line) => {
    const said = line.trim(), indent = width(line.match(/^\s*/)[0]);
    if (fence && said && indent < end) fence = ''; // a block ends together with its item
    if (fence) {
      if (said.startsWith(fence) && !said.replaceAll(fence[0], '')) fence = '';
      return { line, code: true };
    }
    const signs = (!comment && line.match(OPENS)?.[1]) || '', marker = line.match(ITEM)?.[0];
    if (said) item = marker ? width(marker) : Math.min(item, indent);
    if (signs) [fence, end] = [signs, item];
    else comment = opensComment(line, comment);
    return { line, code: Boolean(signs) };
  });
}

const width = (spaces) => spaces.replaceAll('\t', '    ').length;

// Is the next line inside «<!-- … -->». A sign in `code` is an example.
function opensComment(line, comment) {
  const rest = comment ? line : line.replace(/`[^`]+`/g, '');
  const sign = comment ? '-->' : '<!--', at = rest.indexOf(sign);
  return at < 0 ? comment : opensComment(rest.slice(at + sign.length), !comment);
}
