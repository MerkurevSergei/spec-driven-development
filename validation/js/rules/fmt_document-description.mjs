import { headingsOf } from '../description.mjs';

// A paragraph stands right under the title of the document.
export default function check(page) {
  const title = headingsOf(page.text).find(({ level }) => level === 1);
  if (!title) return { places: 0, remarks: [] }; // fmt_document-starts-with-title says it
  return { places: 1, remarks: title.description ? [] : ['под заголовком нет абзаца с описанием документа'] };
}
