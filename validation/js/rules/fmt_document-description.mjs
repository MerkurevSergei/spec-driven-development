import { headingsOf } from '../description.mjs';

// A paragraph stands right under the title of the document.
export default function check(text) {
  const title = headingsOf(text).find(({ level }) => level === 1);
  if (!title) return []; // fmt_document-starts-with-title says it
  return title.description ? [] : ['под заголовком нет абзаца с описанием документа'];
}
