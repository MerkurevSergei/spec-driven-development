// A remark next to the fragment: without its place in the whole document and without the text that the reader sees.
export const brief = (remark, fragment) => remark.replace(/^(строка \d+|\d+\.\d+ [^:]+): /, '')
  .replace(/(:|\?) ([^:?]{9,})$/, (all, sign, text) => fragment.includes(text) ? sign.replace(':', '') : all);
