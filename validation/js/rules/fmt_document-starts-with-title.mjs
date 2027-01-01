// A document starts with its title: nothing stands above it, not even an empty line.
export default function check(page) {
  const first = page.text.replace(/^\uFEFF/, '').split(/\r\n|[\r\n\u2028\u2029]/)[0];
  return { places: 1, remarks: /^#\s+\S/.test(first) ? [] : ['первой строкой нужен «# Заголовок документа»'] };
}
