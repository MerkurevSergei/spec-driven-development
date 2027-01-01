// Words of the site itself in both languages. Titles, notes and examples of checks come from validation/catalog.
const plural = (n, [one, few, many]) => { const a = n % 10, b = n % 100; return a === 1 && b !== 11 ? one : a > 1 && a < 5 && (b < 12 || b > 14) ? few : many; };
const rulesRu = (n) => `${n} ${plural(n, ['правило', 'правила', 'правил'])}`, groupsRu = (n) => `${n} ${plural(n, ['группе', 'группах', 'группах'])}`;
export const T = {
  en: {
    pagesOf: (title) => `Pages of “${title}”`, overview: 'Overview',
    error: 'Error', question: 'Question', ai: 'Checked by AI', noScript: { ai: { name: 'Checked by AI', said: 'A script cannot judge the meaning of a text. An AI agent reads the description and records the result.' }, unchecked: { name: 'No check yet', said: 'There is no automatic check yet. A person checks this rule.' } }, bad: 'Bad', good: 'Good', breaks: (t) => `Breaks the rule “${t}”`,
    runCheck: 'Run the check', runExample: 'Example', runLanguage: (name) => `The check is written in ${name}`,
    runPath: 'Path of the document', runText: 'Fragment of the document',
    runPython: 'Loading Python…', runDictionary: 'Loading the dictionary…', runChanged: 'The text has changed. Press ▶︎.', runClean: 'This rule has no remarks.', runFailed: 'The check did not start. Reload the page and try again.',
    see: (n, g) => n === 0 ? 'No such rules here' : `See ${n} ${n === 1 ? 'rule' : 'rules'} in ${g} ${g === 1 ? 'group' : 'groups'}`, count: (n, g, no) => `${n} rules in ${g} groups.${no ? ` ${no} of them have no check yet.` : ''}`,
    find: 'Find a rule', filter: 'Filter rules', level: 'Level', fAll: 'All', fErrors: 'Errors', fQuestions: 'Questions', fUnchecked: 'No check yet', none: 'No rules found. Change the search or the filter.', shown: '# shown',
    flowLabel: 'Order of the steps', flow: ['Specification', 'Check', 'Cases', 'Tests', 'CI'],
    steps: { check: 'Check', cases: 'Cases', tests: 'Tests' }, stepsLabel: 'Supported steps', stepOn: 'supported', stepOff: 'not supported yet',
    where: { any: 'General rule', object: 'Entity', external: 'External object', described: 'Specification', change: 'Proposed change' }, whereLabel: 'Where the rule applies',
    scope: 'Rules', scopes: { all: 'All', general: 'General', specification: 'Specification' }, showAll: 'Show all', howTo: 'How to read the card of a rule', howToId: 'how-to-read-the-card-of-a-rule',
    states: { on: 'on', off: 'off', unset: 'not set' }, here: 'Check of the text of this page by the general rules', about: (n) => `${n} general rules are for the text of any page. The rules for a specification do not work here.`, read: 'Checked, no violations', idle: 'Nothing to check on this page', close: 'Close', allPages: 'All pages and reasons', page: 'Page', rule: 'Rule', whereOff: 'Where it is off', why: 'Reason', everywhere: 'Every English page', guides: 'Guides in the repository', columns: { on: 'On', off: 'Off', unset: 'Not set' }, total: (n) => `Total (${n} texts)`, catalog: 'Catalog', use: (on, of) => `General rule: on for ${on} of ${of} pages of the site and guides`, notChecked: 'Not checked',
    only: { general: (n, all) => n ? `Only general rules are shown: ${n} of ${all}.` : 'This page has no general rules.', specification: (n, all) => n ? `Only rules for a specification are shown: ${n} of ${all}.` : 'This page has only general rules.' },
  },
  ru: {
    pagesOf: (title) => `Страницы раздела «${title}»`, overview: 'Обзор',
    error: 'Ошибка', question: 'Вопрос', ai: 'Проверка ИИ', noScript: { ai: { name: 'Проверка ИИ', said: 'Скрипт не определяет смысл текста. ИИ читает описание и записывает результат.' }, unchecked: { name: 'Без проверки', said: 'Автоматической проверки пока нет. Правило проверяет человек.' } }, bad: 'Плохо', good: 'Хорошо', breaks: (t) => `Нарушено правило «${t}»`,
    runCheck: 'Запустить проверку', runExample: 'Пример', runLanguage: (name) => `Проверка написана на ${name}`,
    runPath: 'Путь к документу', runText: 'Фрагмент документа',
    runPython: 'Загружается Python…', runDictionary: 'Загружается словарь…', runChanged: 'Текст изменён. Нажмите ▶︎.', runClean: 'Замечаний по этому правилу нет.', runFailed: 'Не удалось запустить проверку. Обновите страницу и попробуйте ещё раз.',
    see: (n, g) => n === 0 ? 'Таких правил здесь нет' : `${rulesRu(n)} в ${groupsRu(g)}`, count: (n, g, no) => `Здесь ${rulesRu(n)} в ${groupsRu(g)}.${no ? ` Без проверки пока ${no}.` : ''}`,
    find: 'Найти правило', filter: 'Отбор правил', level: 'Замечание', fAll: 'Все', fErrors: 'Ошибки', fQuestions: 'Вопросы', fUnchecked: 'Без проверки', none: 'Правила не найдены. Измените запрос или отбор.', shown: 'Найдено: #',
    flowLabel: 'Порядок этапов', flow: ['Спецификация', 'Проверка', 'Случаи', 'Тесты', 'CI'],
    steps: { check: 'Проверка', cases: 'Случаи', tests: 'Тесты' }, stepsLabel: 'Поддерживаемые этапы', stepOn: 'поддерживается', stepOff: 'пока не поддерживается',
    where: { any: 'Общее правило', object: 'Сущность', external: 'Внешний объект', described: 'Спецификация', change: 'Предлагаемое изменение' }, whereLabel: 'Область действия правила',
    scope: 'Правила', scopes: { all: 'Все', general: 'Общие', specification: 'Спецификация' }, showAll: 'Показать все', howTo: 'Как читать карточку правила', howToId: 'как-читать-карточку-правила',
    states: { on: 'включено', off: 'отключено', unset: 'не определено' }, here: 'Проверка текста страницы по общим правилам', about: (n) => `К тексту страницы применяются общие правила, сейчас ${n}. Правила для спецификации здесь не действуют.`, read: 'Проверено, нарушений нет', idle: 'На странице нечего проверять', close: 'Закрыть', allPages: 'Все страницы и причины', page: 'Страница', rule: 'Правило', whereOff: 'Где отключено', why: 'Причина', everywhere: 'Каждая русская страница', guides: 'Руководства в репозитории', columns: { on: 'Включено', off: 'Отключено', unset: 'Не определено' }, total: (n) => `Итого (${n} ${plural(n, ['текст', 'текста', 'текстов'])})`, catalog: 'Каталог', use: (on, of) => `Общее правило: включено для ${on} из ${of} страниц и руководств`, notChecked: 'Не проверяются',
    only: { general: (n, all) => n ? `Показаны только общие правила: ${n} из ${all}.` : 'На этой странице нет общих правил.', specification: (n, all) => n ? `Показаны только правила для спецификации: ${n} из ${all}.` : 'На этой странице есть только общие правила.' },
  },
};
