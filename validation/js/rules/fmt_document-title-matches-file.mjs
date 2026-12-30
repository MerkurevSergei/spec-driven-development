// The title of the document is the name of its file. The site and the commands of a project run this file.
export default function check(text, file) {
  const first = text.replace(/^\uFEFF/, '').split(/\r\n|[\r\n\u2028\u2029]/).find((line) => line.trim());
  const title = first?.match(/^#\s+(\S.*)$/)?.[1].trim();
  if (!title) return []; // fmt_document-starts-with-title says it
  const name = file.split('/').at(-1).replace(/(?<=.)\.[^.]+$/, '');
  // macOS writes «й» in names of files as two signs
  return title.normalize('NFC') === name.normalize('NFC') ? [] : [`заголовок «${title}» не совпадает с именем файла`];
}
