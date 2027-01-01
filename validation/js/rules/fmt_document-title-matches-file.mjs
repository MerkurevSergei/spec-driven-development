// The title of the document is the name of its file. The site and the commands of a project run this file.
export default function check(page) {
  const first = page.text.replace(/^\uFEFF/, '').split(/\r\n|[\r\n\u2028\u2029]/).find((line) => line.trim());
  const title = first?.match(/^#\s+(\S.*)$/)?.[1].trim();
  if (!title) return { places: 0, remarks: [] }; // fmt_document-starts-with-title says it
  const name = page.file.split('/').at(-1).replace(/(?<=.)\.[^.]+$/, '');
  // macOS writes «й» in names of files as two signs
  const isSame = title.normalize('NFC') === name.normalize('NFC');
  return { places: 1, remarks: isSame ? [] : [`заголовок «${title}» не совпадает с именем файла`] };
}
