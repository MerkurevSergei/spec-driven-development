// Words of the site itself in both languages. Titles, notes and examples of checks come from validation/catalog.
const plural = (n, [one, few, many]) => { const a = n % 10, b = n % 100; return a === 1 && b !== 11 ? one : a > 1 && a < 5 && (b < 12 || b > 14) ? few : many; };
const rulesRu = (n) => `${n} ${plural(n, ['правило', 'правила', 'правил'])}`, groupsRu = (n) => `${n} ${plural(n, ['группе', 'группах', 'группах'])}`;
export const T = {
  en: {
    pagesOf: (title) => `Pages of “${title}”`, overview: 'Overview', guide: 'Start with the page [“Document format”](overview/document/). The origin of the rules is on the page [“Sources”](overview/sources/).',
    error: 'Error', question: 'Question', unchecked: 'No check yet', silent: 'There is no automatic check yet. A person checks this rule.', must: 'Requirement', bad: 'Bad', good: 'Good', output: (step) => `Message of the step “${step}”`, breaks: (t) => `Breaks the rule “${t}”`,
    see: (n, g) => `See ${n} rules in ${g} groups`, count: (n, g, no) => `${n} rules in ${g} groups.${no ? ` ${no} of them have no check yet.` : ''}`,
    find: 'Find a rule', filter: 'Filter rules', level: 'Level', fAll: 'All', fErrors: 'Errors', fQuestions: 'Questions', fUnchecked: 'No check yet', none: 'No rules found. Change the search or the filter.', shown: '# shown',
    flowLabel: 'Order of the steps', flow: ['Specification', 'Check', 'Cases', 'Tests', 'CI'],
    steps: { check: 'Check', cases: 'Cases', tests: 'Tests' }, stepsLabel: 'Supported steps', stepOn: 'supported', stepOff: 'not supported yet',
    where: { any: 'Any document', prose: 'Algorithm and plain text', text: 'Plain text', algorithm: 'Algorithm', action: 'Algorithm, the cell “Действие” (action)', object: 'Object' }, whereLabel: 'Where the rule applies',
    kind: 'Document', kinds: { all: 'Any document', object: 'Object', algorithm: 'Algorithm', text: 'Plain text' },
    card: 'A card shows the kind of document and the steps that the good example has passed in an automatic run. The sign ✓ means that the step is completed, the sign — means that the step does not support this rule yet.',
    russianOnly: 'The scripts read specifications written in Russian. The gray line under each example is its translation.',
    title: 'Specification checks and test generation', description: (n) => `${n} rules for specifications written in Markdown tables.`,
    lead: (n, no) => `The scripts find ambiguous and wrong places in a specification and then create tests from the documents of objects. The standard has ${n} rules, each with a bad and a good example. ${no} rules have no automatic check yet.`,
    levels: 'An **error** makes the check fail in CI. A **question** marks a possibly ambiguous place, and a person decides. A remark about the wording can be an error only in an algorithm, in other documents it is always a question. A project can turn off any rule in the [settings](../overview/settings/).',
  },
  ru: {
    pagesOf: (title) => `Страницы раздела «${title}»`, overview: 'Обзор', guide: 'Начните со страницы [«Формат документа»](overview/document/). Происхождение правил описано на странице [«Источники»](overview/sources/).',
    error: 'Ошибка', question: 'Вопрос', unchecked: 'Без проверки', silent: 'Автоматической проверки пока нет. Правило проверяет человек.', must: 'Требование', bad: 'Плохо', good: 'Хорошо', output: (step) => `Сообщение этапа «${step}»`, breaks: (t) => `Нарушено правило «${t}»`,
    see: (n, g) => `${rulesRu(n)} в ${groupsRu(g)}`, count: (n, g, no) => `Здесь ${rulesRu(n)} в ${groupsRu(g)}.${no ? ` Без проверки пока ${no}.` : ''}`,
    find: 'Найти правило', filter: 'Отбор правил', level: 'Замечание', fAll: 'Все', fErrors: 'Ошибки', fQuestions: 'Вопросы', fUnchecked: 'Без проверки', none: 'Правила не найдены. Измените запрос или отбор.', shown: 'Найдено: #',
    flowLabel: 'Порядок этапов', flow: ['Спецификация', 'Проверка', 'Случаи', 'Тесты', 'CI'],
    steps: { check: 'Проверка', cases: 'Случаи', tests: 'Тесты' }, stepsLabel: 'Поддерживаемые этапы', stepOn: 'поддерживается', stepOff: 'пока не поддерживается',
    where: { any: 'Любой документ', prose: 'Алгоритм и обычный текст', text: 'Обычный текст', algorithm: 'Алгоритм', action: 'Алгоритм, ячейка «Действие»', object: 'Объект' }, whereLabel: 'Область действия правила',
    kind: 'Документ', kinds: { all: 'Любой документ', object: 'Объект', algorithm: 'Алгоритм', text: 'Обычный текст' },
    card: 'На карточке указаны вид документа и этапы, которые хороший пример прошёл при автоматическом запуске. Знак ✓ означает, что этап выполнен, прочерк — что этап пока не поддерживает это правило.',
    title: 'Проверка спецификаций и генерация тестов', description: (n) => `${rulesRu(n)} для спецификаций в таблицах Markdown.`,
    lead: (n, no) => `Скрипты находят в спецификации неоднозначные и ошибочные места, а затем создают тесты по документам объектов. Стандарт содержит ${rulesRu(n)}, у каждого есть плохой и хороший пример. Для ${no} из них автоматической проверки пока нет.`,
    levels: '**Ошибка** останавливает CI. **Вопрос** указывает на возможную неоднозначность, решение принимает человек. Замечание к формулировке может быть ошибкой только в алгоритме, в остальных документах это всегда вопрос. Любое правило можно выключить в [настройках](../overview/settings/) проекта.',
  },
};
