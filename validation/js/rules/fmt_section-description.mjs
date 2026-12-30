import { headingsOf, isObject } from '../description.mjs';

// A section with subsections says what is common to them. In the document of an object the standard says what each section holds.
export default function check(text) {
  const headings = headingsOf(text);
  if (isObject(headings)) return [];
  return headings.flatMap(({ level, title, description }, i) => (level > 1 && headings[i + 1]?.level > level && !description
    ? [`под заголовком «${title}» нет абзаца с описанием раздела`] : []));
}
