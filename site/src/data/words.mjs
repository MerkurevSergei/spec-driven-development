// Words of the site itself in both languages. Titles, notes and examples of checks come from validation/catalog.
const plural = (n, [one, few, many]) => { const a = n % 10, b = n % 100; return a === 1 && b !== 11 ? one : a > 1 && a < 5 && (b < 12 || b > 14) ? few : many; };
const rulesRu = (n) => `${n} ${plural(n, ['правило', 'правила', 'правил'])}`, groupsRu = (n) => `${n} ${plural(n, ['группе', 'группах', 'группах'])}`;
export const T = {
  en: {
    all: 'All groups', overview: 'Overview', start: 'Start', guide: 'New here? Begin with [the document](overview/document/): its sections, tables and headings.',
    error: 'Error', question: 'Question', unchecked: 'No check yet', silent: 'No step finds this yet. For now a person checks it.', bad: 'Bad', good: 'Good', output: (step) => `Step “${step}” says`, breaks: (t) => `Breaks the rule “${t}”`,
    see: (n, g) => `See ${n} rules in ${g} groups`, count: (n, g, no) => `${n} rules in ${g} groups.${no ? ` ${no} of them have no check yet.` : ''}`,
    find: 'Find a rule', filter: 'Filter rules', level: 'Level', fAll: 'All', fErrors: 'Errors', fQuestions: 'Questions', fUnchecked: 'No check yet', none: 'No rules match. Try another word.', shown: '# shown',
    flowLabel: 'Where the checks run', flow: ['Write the spec', 'Check it', 'Pick cases', 'Write tests', 'Run CI'],
    steps: { check: 'Check', cases: 'Cases', tests: 'Tests' }, stepsLabel: 'Steps that work for this', stepOn: 'works', stepOff: 'not yet',
    where: { any: 'Any document', prose: 'Algorithm and plain text', text: 'Plain text', algorithm: 'Algorithm', action: 'Algorithm, the cell “Действие” (action)', object: 'Object' }, whereLabel: 'Where the rule works',
    kind: 'Document', kinds: { all: 'Any document', object: 'Object', algorithm: 'Algorithm', text: 'Plain text' },
    card: 'A card names the document where the rule works and the steps that its good example has passed in a real run: ✓ means that the step worked, — means that the program cannot do it yet.',
    russianOnly: 'The scripts read specifications written in Russian. The gray line under each example is its translation.',
    title: 'Check the spec. Generate the tests.', description: (n) => `${n} rules for specifications written in Markdown tables.`,
    lead: (n, no) => `The scripts read a specification and point at the exact place that can go wrong. There are ${n} rules, every one with a bad and a good example. ${no} rules have no check yet.`,
    levels: 'An **error** makes the check fail in CI. A **question** is a sign of trouble: a person decides. A remark about the wording is an error only in an algorithm, in any other document it is a question. A project can turn off any rule in its [settings](../overview/settings/).',
  },
  ru: {
    all: 'Все группы', overview: 'Обзор', start: 'Начало', guide: 'Первый раз здесь? Начните с [документа](overview/document/): его разделы, таблицы и заголовки.',
    error: 'Ошибка', question: 'Вопрос', unchecked: 'Без проверки', silent: 'Этого пока не находит ни один шаг. Проверяет человек.', bad: 'Плохо', good: 'Хорошо', output: (step) => `Отвечает шаг «${step}»`, breaks: (t) => `Нарушено правило «${t}»`,
    see: (n, g) => `${rulesRu(n)} в ${groupsRu(g)}`, count: (n, g, no) => `Здесь ${rulesRu(n)} в ${groupsRu(g)}.${no ? ` Без проверки пока ${no}.` : ''}`,
    find: 'Найти правило', filter: 'Отбор правил', level: 'Вид', fAll: 'Все', fErrors: 'Ошибки', fQuestions: 'Вопросы', fUnchecked: 'Без проверки', none: 'Ничего не нашлось. Попробуйте другое слово.', shown: 'Найдено: #',
    flowLabel: 'Когда работают проверки', flow: ['Написать спецификацию', 'Проверить', 'Подобрать случаи', 'Записать тесты', 'Запустить CI'],
    steps: { check: 'Проверка', cases: 'Случаи', tests: 'Тесты' }, stepsLabel: 'Какие шаги здесь работают', stepOn: 'работает', stepOff: 'пока нет',
    where: { any: 'Любой документ', prose: 'Алгоритм и обычный текст', text: 'Обычный текст', algorithm: 'Алгоритм', action: 'Алгоритм, ячейка «Действие»', object: 'Объект' }, whereLabel: 'Где работает правило',
    kind: 'Документ', kinds: { all: 'Любой документ', object: 'Объект', algorithm: 'Алгоритм', text: 'Обычный текст' },
    card: 'На карточке названы документ, где правило работает, и этапы, которые её хороший пример прошёл на деле: ✓ — этап получился, прочерк — программа этого пока не умеет.',
    title: 'Проверьте спецификацию. Создайте тесты.', description: (n) => `${rulesRu(n)} для спецификаций в таблицах Markdown.`,
    lead: (n, no) => `Скрипты читают спецификацию и показывают места, из-за которых её поймут или исполнят неверно. Всего здесь ${rulesRu(n)}, у каждого есть плохой и хороший пример. Без проверки пока ${rulesRu(no)}.`,
    levels: '**Ошибка** останавливает CI. **Вопрос** — признак неясного места, решает человек. Замечание к словам бывает ошибкой только в алгоритме, в остальных документах это вопрос. Любое правило можно выключить в [настройках](../overview/settings/) проекта.',
  },
};
