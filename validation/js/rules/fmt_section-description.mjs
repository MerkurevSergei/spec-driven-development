import { headingsOf, isObject } from '../description.mjs';

// A section with subsections says what is common to them. In the document of an object the standard says what each section holds.
export default function check(text, file, plain) {
  return sections(text, plain).filter(({ description }) => !description).map(({ title }) => `под заголовком «${title}» нет абзаца с описанием раздела`);
}

export const places = (text, plain) => sections(text, plain).length;

function sections(text, plain) {
  const headings = headingsOf(text);
  return isObject(headings, plain) ? [] : headings.filter(({ level }, i) => level > 1 && headings[i + 1]?.level > level);
}
