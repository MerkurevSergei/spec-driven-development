import { describedIn } from '../description.mjs';

const SEAM = '\u2063'; // an invisible sign between joined words, no text has it

// The description under a heading does not start with the name from this heading.
export default function check(text, file, ordinary) {
  return describedIn(text, ordinary).flatMap(({ kind, title, description }) => {
    const isMethod = kind === 'method';
    const name = plain(title).replace(/^\d+(?:\.\d+)*[.)]?\s+(?=\p{Lu})/u, '').replace(isMethod ? /\(.*$/ : /$/, '').trim();
    if (!name) return [];
    const said = plain(description), repeats = [`описание начинается с названия «${name}» из заголовка`];
    if (isMethod && apart(name) !== name) // «Записать событие …» says what the method does, only «ЗаписатьСобытие …» is its name
      return said.toLowerCase().startsWith(name.toLowerCase()) && !/^[\p{L}\p{N}]/u.test(said.slice(name.length)) ? repeats : [];
    // «СтатусЗадачи» is «Статус задачи» in a text, but «На стройке» is not «Настройке», and «JavaScript» is not «Java»
    const words = apart(name).replace(/[.*+?^${}()|[\]\\/]/g, '\\$&').replace(/\s+|\u2063/g, (gap) => (gap === SEAM ? `[\\s${SEAM}]*` : `(?:\\s+|${SEAM})`));
    // «Закрыть задачу» under «Закрыть()» says what the method does, «Закрыть() …» and «Закрыть — …» repeat the name
    const end = isMethod ? '(?:\\(|\\s*(?:\\(\\s*\\)|[—–:]|[-‑](?![\\p{L}\\p{N}])))' : `(?![${SEAM}‑-]?[\\p{L}\\p{N}])`; // «‑» does not break a line
    return new RegExp(`^${words}${end}`, 'iu').test(apart(said)) ? repeats : [];
  });
}

export const places = (text, ordinary) => describedIn(text, ordinary).filter(({ description }) => description).length;

function plain(text) {
  return text.normalize('NFC').replace(/\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/[*_`«»"]/g, '').trim();
}

// «ИННКонтрагента» → «ИНН», a seam, «Контрагента»
function apart(text) {
  return text.replace(/(?<=[\p{Ll}\p{N}])(?=\p{Lu})|(?<=\p{Lu})(?=\p{Lu}\p{Ll})/gu, SEAM);
}
