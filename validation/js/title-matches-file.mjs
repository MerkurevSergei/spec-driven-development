// The title of the document is the name of its file. The site runs this file, CI runs the same rule in document.py:
// validation/tests/test_js.py compares their answers.
export default function check(text, file) {
  const titles = text.split(/\r\n|\r|\n/).map((line) => line.match(/^#\s+(.*)$/)).filter(Boolean);
  if (!titles.length) return ['нет заголовка документа'];
  const title = titles.at(-1)[1].trim(), name = file.split('/').at(-1).replace(/(?<=.)\.[^.]+$/, '');
  return title === name ? [] : [`заголовок «${title}» не совпадает с именем файла`];
}
