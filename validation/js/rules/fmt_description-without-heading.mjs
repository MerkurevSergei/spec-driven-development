import { headingsOf, isObject } from '../description.mjs';

// The description under a heading does not start with the name from this heading.
export default function check(text) {
  const headings = headingsOf(text), inObject = isObject(headings);
  let section = '';
  return headings.flatMap(({ level, title, description }) => {
    if (level === 2) section = title;
    const isMethod = inObject && level === 3 && section === 'Методы', name = plain(title).replace(/^\d+(?:\.\d+)*[.)]?\s+(?=\p{Lu})/u, '').replace(isMethod ? /\(.*$/ : /$/, '').trim();
    if (!name) return [];
    // «СтатусЗадачи» is «Статус задачи» in a text
    const words = name.replace(/(?<=[\p{Ll}\p{N}])(?=\p{Lu})/gu, ' ').split(/\s+/).map((word) => word.replace(/[.*+?^${}()|[\]\\/]/g, '\\$&'));
    // «Закрыть задачу» under «Закрыть()» says what the method does, «Закрыть — …» repeats the name
    const end = isMethod ? '\\s*(?:\\(.*\\))?\\s*[—–:-]' : '(?!-?[\\p{L}\\p{N}])';
    return new RegExp(`^${words.join('\\s*')}${end}`, 'iu').test(plain(description)) ? [`описание начинается с названия «${name}» из заголовка`] : [];
  });
}

function plain(text) {
  return text.normalize('NFC').replace(/\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/[*_`«»"]/g, '').trim();
}
