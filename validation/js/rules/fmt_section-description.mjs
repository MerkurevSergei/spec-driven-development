import { headingsOf, isObject } from '../description.mjs';

// A section with subsections says what is common to them. In the document of an object the standard says what each section holds.
export default function check(page) {
  const headings = headingsOf(page.text);
  const sections = isObject(headings, page.plain) ? [] : headings.filter(({ level }, i) => level > 1 && headings[i + 1]?.level > level);
  const remarks = sections.filter(({ description }) => !description).map(({ title }) => `под заголовком «${title}» нет абзаца с описанием раздела`);
  return { places: sections.length, remarks };
}
