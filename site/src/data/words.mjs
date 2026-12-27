// Words of the site itself in both languages. Titles, notes and examples of checks come from validation/catalog.
const plural = (n, [one, few, many]) => { const a = n % 10, b = n % 100; return a === 1 && b !== 11 ? one : a > 1 && a < 5 && (b < 12 || b > 14) ? few : many; };
const checksRu = (n) => `${n} ${plural(n, ['проверка', 'проверки', 'проверок'])}`, groupsRu = (n) => `${n} ${plural(n, ['группе', 'группах', 'группах'])}`;
export const T = {
  en: {
    names: { wording: 'Wording', algorithm: 'Algorithm', object: 'Object' }, all: 'All groups', overview: 'Overview',
    error: 'Error', question: 'Question', bad: 'Bad', good: 'Good', output: (step) => `Step “${step}” says`, breaks: (t) => `Breaks the rule “${t}”`,
    see: (n, g) => `See ${n} checks in ${g} groups`, count: (n, g) => `${n} checks in ${g} groups.`,
    find: 'Find a check', filter: 'Filter checks', level: 'Level', fAll: 'All', fErrors: 'Errors', fQuestions: 'Questions', none: 'No checks match. Try another word.', shown: '# shown',
    flowLabel: 'Where the checks run', flow: ['Write the spec', 'Check it', 'Pick cases', 'Write tests', 'Run CI'],
    steps: { check: 'Check', cases: 'Cases', tests: 'Tests' }, stepsLabel: 'Steps that work for this', stepOn: 'works', stepOff: 'not yet', fCheck: 'Found by the check', fCases: 'Found by cases',
    stepsNote: 'The marks come from a real run: every good example goes through the check, the picking of cases and the writing of tests. ✓ means that the step worked, — means that the program cannot do it yet.', stepsFound: 'Some mistakes show only when the cases are picked.',
    russianOnly: 'The scripts read specifications written in Russian. The gray line under each example is its translation.',
    title: 'Check the spec. Generate the tests.', description: (n) => `${n} checks for specifications written in Markdown tables.`,
    lead: (n) => `Three scripts read a specification and point at the exact words that can go wrong. Each has its own list: ${n} checks in total, every one with a bad and a good example.`,
    levels: 'An **error** makes the check fail in CI. A **question** is a sign of trouble: a person decides.', levelsWording: 'Errors are for algorithms only. In any other document every remark is a question.', levelsObject: 'Every check here is an **error**: the generator stops and does not write the tests.',
    intro: { wording: 'Checks the text of any document. Two people must read a sentence in the same way.', algorithm: 'Checks an algorithm written as tables: input, steps, output and a worked example.', object: 'Checks the document of an object: fields, types, methods and expressions.' },
    what: { wording: 'Reads the text of any document: sentences, terms, links. Finds words that two people understand differently.', algorithm: 'Reads an algorithm written as tables: input, steps, output. Finds missing cases and examples that contradict the rules.', object: 'Reads the document of an object: fields, methods, conditions. Finds what the test generator cannot run.' },
  },
  ru: {
    names: { wording: 'Аналитика', algorithm: 'Алгоритм', object: 'Объект' }, all: 'Все группы', overview: 'Обзор',
    error: 'Ошибка', question: 'Вопрос', bad: 'Плохо', good: 'Хорошо', output: (step) => `Отвечает шаг «${step}»`, breaks: (t) => `Нарушено правило «${t}»`,
    see: (n, g) => `${checksRu(n)} в ${groupsRu(g)}`, count: (n, g) => `Здесь ${checksRu(n)} в ${groupsRu(g)}.`,
    find: 'Найти проверку', filter: 'Отбор проверок', level: 'Вид', fAll: 'Все', fErrors: 'Ошибки', fQuestions: 'Вопросы', none: 'Ничего не нашлось. Попробуйте другое слово.', shown: 'Найдено: #',
    flowLabel: 'Когда работают проверки', flow: ['Написать спецификацию', 'Проверить', 'Подобрать случаи', 'Записать тесты', 'Запустить CI'],
    steps: { check: 'Проверка', cases: 'Случаи', tests: 'Тесты' }, stepsLabel: 'Какие шаги здесь работают', stepOn: 'работает', stepOff: 'пока нет', fCheck: 'Находит проверка', fCases: 'Находит подбор случаев',
    stepsNote: 'Отметки ставит настоящий прогон: каждый хороший пример идёт через проверку, подбор случаев и запись тестов. ✓ — шаг получился, прочерк — программа этого пока не умеет.', stepsFound: 'Часть ошибок видна только при подборе случаев.',
    title: 'Проверьте спецификацию. Создайте тесты.', description: (n) => `${checksRu(n)} для спецификаций в таблицах Markdown.`,
    lead: (n) => `Три скрипта читают спецификацию и показывают слова, из-за которых её поймут неверно. У каждого скрипта свой список, всего ${checksRu(n)}. У каждой есть плохой и хороший пример.`,
    levels: '**Ошибка** останавливает CI. **Вопрос** — признак неясного места, решает человек.', levelsWording: 'Ошибки бывают только в алгоритме. В любом другом документе каждое замечание — вопрос.', levelsObject: 'Каждая проверка здесь — **ошибка**: генератор останавливается и не создаёт тесты.',
    intro: { wording: 'Проверяет текст любого документа. Два человека должны прочитать предложение одинаково.', algorithm: 'Проверяет алгоритм, записанный таблицами: вход, шаги, выход и разбор примера.', object: 'Проверяет документ объекта: поля, типы, методы и выражения.' },
    what: { wording: 'Читает текст любого документа: предложения, термины, ссылки. Находит слова, которые два человека поймут по-разному.', algorithm: 'Читает алгоритм, записанный таблицами: вход, шаги, выход. Находит пропущенные случаи и примеры, которые противоречат правилам.', object: 'Читает документ объекта: поля, методы, условия. Находит то, что генератор тестов не сможет выполнить.' },
  },
};
