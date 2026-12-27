// Words of the site itself in both languages. Titles, notes and examples of checks come from validation/catalog.
const plural = (n, [one, few, many]) => { const a = n % 10, b = n % 100; return a === 1 && b !== 11 ? one : a > 1 && a < 5 && (b < 12 || b > 14) ? few : many; };
const rulesRu = (n) => `${n} ${plural(n, ['правило', 'правила', 'правил'])}`, groupsRu = (n) => `${n} ${plural(n, ['группе', 'группах', 'группах'])}`;
export const T = {
  en: {
    names: { wording: 'Wording', algorithm: 'Algorithm', object: 'Object' }, all: 'All groups', overview: 'Overview', start: 'Start', guide: 'New here? Begin with [the document](overview/document/): its sections, tables and headings.',
    error: 'Error', question: 'Question', unchecked: 'No check yet', silent: 'No step finds this yet. For now a person checks it.', bad: 'Bad', good: 'Good', output: (step) => `Step “${step}” says`, breaks: (t) => `Breaks the rule “${t}”`,
    see: (n, g) => `See ${n} rules in ${g} groups`, count: (n, g, no) => `${n} rules in ${g} groups.${no ? ` ${no} of them have no check yet.` : ''}`,
    find: 'Find a rule', filter: 'Filter rules', level: 'Level', fAll: 'All', fErrors: 'Errors', fQuestions: 'Questions', fUnchecked: 'No check yet', none: 'No rules match. Try another word.', shown: '# shown',
    flowLabel: 'Where the checks run', flow: ['Write the spec', 'Check it', 'Pick cases', 'Write tests', 'Run CI'],
    steps: { check: 'Check', cases: 'Cases', tests: 'Tests' }, stepsLabel: 'Steps that work for this', stepOn: 'works', stepOff: 'not yet', fCheck: 'Found by the check', fCases: 'Found by cases',
    stepsNote: 'The marks come from a real run: every good example goes through the check, the picking of cases and the writing of tests. ✓ means that the step worked, — means that the program cannot do it yet.', stepsFound: 'Some mistakes show only when the cases are picked.',
    russianOnly: 'The scripts read specifications written in Russian. The gray line under each example is its translation.',
    title: 'Check the spec. Generate the tests.', description: (n) => `${n} rules for specifications written in Markdown tables.`,
    lead: (n, no) => `Three scripts read a specification and point at the exact words that can go wrong. Each has its own list: ${n} rules in total, every one with a bad and a good example. ${no} rules have no check yet.`,
    levels: 'An **error** makes the check fail in CI. A **question** is a sign of trouble: a person decides.', levelsWording: 'Errors are for algorithms only. In any other document every remark is a question.', levelsObject: 'A broken rule is an **error**: the generator stops and does not write the tests. A project can turn off any rule in its settings.',
    intro: { wording: 'Checks the text of any document. Two people must read a sentence in the same way.', algorithm: 'Checks an algorithm written as tables: input, steps, output and a worked example.', object: 'Checks the document of an object: fields, types, methods and expressions.' },
    what: { wording: 'Reads the text of any document: sentences, terms, links. Finds words that two people understand differently.', algorithm: 'Reads an algorithm written as tables: input, steps, output. Finds missing cases and examples that contradict the rules.', object: 'Reads the document of an object: fields, methods, conditions. Finds what the test generator cannot run.' },
  },
  ru: {
    names: { wording: 'Аналитика', algorithm: 'Алгоритм', object: 'Объект' }, all: 'Все группы', overview: 'Обзор', start: 'Начало', guide: 'Первый раз здесь? Начните с [документа](overview/document/): его разделы, таблицы и заголовки.',
    error: 'Ошибка', question: 'Вопрос', unchecked: 'Без проверки', silent: 'Этого пока не находит ни один шаг. Проверяет человек.', bad: 'Плохо', good: 'Хорошо', output: (step) => `Отвечает шаг «${step}»`, breaks: (t) => `Нарушено правило «${t}»`,
    see: (n, g) => `${rulesRu(n)} в ${groupsRu(g)}`, count: (n, g, no) => `Здесь ${rulesRu(n)} в ${groupsRu(g)}.${no ? ` Без проверки пока ${no}.` : ''}`,
    find: 'Найти правило', filter: 'Отбор правил', level: 'Вид', fAll: 'Все', fErrors: 'Ошибки', fQuestions: 'Вопросы', fUnchecked: 'Без проверки', none: 'Ничего не нашлось. Попробуйте другое слово.', shown: 'Найдено: #',
    flowLabel: 'Когда работают проверки', flow: ['Написать спецификацию', 'Проверить', 'Подобрать случаи', 'Записать тесты', 'Запустить CI'],
    steps: { check: 'Проверка', cases: 'Случаи', tests: 'Тесты' }, stepsLabel: 'Какие шаги здесь работают', stepOn: 'работает', stepOff: 'пока нет', fCheck: 'Находит проверка', fCases: 'Находит подбор случаев',
    stepsNote: 'Отметки ставит настоящий прогон: каждый хороший пример идёт через проверку, подбор случаев и запись тестов. ✓ — шаг получился, прочерк — программа этого пока не умеет.', stepsFound: 'Часть ошибок видна только при подборе случаев.',
    title: 'Проверьте спецификацию. Создайте тесты.', description: (n) => `${rulesRu(n)} для спецификаций в таблицах Markdown.`,
    lead: (n, no) => `Три скрипта читают спецификацию и показывают слова, из-за которых её поймут неверно. У каждого скрипта свой список, всего ${rulesRu(n)}. У каждого правила есть плохой и хороший пример. Без проверки пока ${rulesRu(no)}.`,
    levels: '**Ошибка** останавливает CI. **Вопрос** — признак неясного места, решает человек.', levelsWording: 'Ошибки бывают только в алгоритме. В любом другом документе каждое замечание — вопрос.', levelsObject: 'Нарушенное правило — это **ошибка**: генератор останавливается и не создаёт тесты. Любое правило можно выключить в настройках проекта.',
    intro: { wording: 'Проверяет текст любого документа. Два человека должны прочитать предложение одинаково.', algorithm: 'Проверяет алгоритм, записанный таблицами: вход, шаги, выход и разбор примера.', object: 'Проверяет документ объекта: поля, типы, методы и выражения.' },
    what: { wording: 'Читает текст любого документа: предложения, термины, ссылки. Находит слова, которые два человека поймут по-разному.', algorithm: 'Читает алгоритм, записанный таблицами: вход, шаги, выход. Находит пропущенные случаи и примеры, которые противоречат правилам.', object: 'Читает документ объекта: поля, методы, условия. Находит то, что генератор тестов не сможет выполнить.' },
  },
};
