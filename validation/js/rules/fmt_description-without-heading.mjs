import { headingsOf, isObject } from '../description.mjs';

// The description under a heading does not start with the name from this heading.
export default function check(text) {
  const headings = headingsOf(text), inObject = isObject(headings);
  let section = '';
  return headings.flatMap(({ level, title, description }, i) => {
    if (level === 2) section = title;
    const isMethod = inObject && level === 3 && section === 'Методы', isType = inObject && level === 3 && section === 'Типы и перечисления';
    // without subsections the paragraph is the start of the text of the section, not a description
    if (level > 1 && !isMethod && !isType && !(headings[i + 1]?.level > level)) return [];
    const name = plain(title).replace(/^\d+(?:\.\d+)*[.)]?\s+(?=\p{Lu})/u, '').replace(isMethod ? /\(.*$/ : /$/, '').trim();
    if (!name) return [];
    // «СтатусЗадачи» is «Статус задачи» in a text, but «На стройке» is not «Настройке»
    const words = apart(name).replace(/[.*+?^${}()|[\]\\/]/g, '\\$&').replace(/\s+/g, '\\s+');
    // «Закрыть задачу» under «Закрыть()» says what the method does, «Закрыть() …» and «Закрыть — …» repeat the name
    const end = isMethod ? '(?:\\(|\\s*(?:\\(\\s*\\)|[—–:]|[-‑](?![\\p{L}\\p{N}])))' : '(?![-‑]?[\\p{L}\\p{N}])'; // the second dash does not break a line
    const said = plain(description), isJoined = isMethod && apart(name) !== name; // «ПовыситьПриоритет увеличивает …»: only the name is written so
    const isName = isJoined && said.startsWith(name) && !/^[\p{L}\p{N}]/u.test(said.slice(name.length));
    return isName || new RegExp(`^${words}${end}`, 'iu').test(apart(said)) ? [`описание начинается с названия «${name}» из заголовка`] : [];
  });
}

function plain(text) {
  return text.normalize('NFC').replace(/\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/[*_`«»"]/g, '').trim();
}

// «ИННКонтрагента» → «ИНН Контрагента»
function apart(text) {
  return text.replace(/(?<=[\p{Ll}\p{N}])(?=\p{Lu})|(?<=\p{Lu})(?=\p{Lu}\p{Ll})/gu, ' ');
}
