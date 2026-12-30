import { headingsOf } from '../description.mjs';

// The description of a document, a type or a method does not start with the name from its heading.
export default function check(text) {
  const headings = headingsOf(text), isObject = headings.some(({ level, title }) => level === 2 && title === 'Техническое соответствие');
  let section = '', first = true;
  return headings.flatMap(({ level, title, description }) => {
    if (level === 2) section = title;
    const isDocument = level === 1 && first, isType = isObject && level === 3 && section === 'Типы и перечисления', isMethod = isObject && level === 3 && section === 'Методы';
    if (level === 1) first = false;
    if (!isDocument && !isType && !isMethod) return [];
    const name = plain(title).replace(/\(.*$/, isMethod ? '' : '$&').trim();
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
