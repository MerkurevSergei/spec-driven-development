// A document starts with its title, only empty lines may stand above it.
export default function check(text) {
  const first = text.replace(/^\uFEFF/, '').split(/\r\n|[\r\n\u2028\u2029]/).find((line) => line.trim());
  return /^#\s+\S/.test(first ?? '') ? [] : ['первой строкой нужен «# Заголовок документа»'];
}
