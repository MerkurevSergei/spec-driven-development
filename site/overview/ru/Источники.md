# Источники

Стандарт опирается на опубликованные работы, которые перечислены ниже. Формулировки правил, примеры и скрипты написаны для стандарта отдельно.

## Источники блоков

| Связь | Значение |
|---|---|
| Взято | Идея блока или части правил блока взята из указанной работы |
| Совпадает | Та же идея есть в указанной работе, но заимствование не подтверждено |
| Собственное решение | Внешний источник не использован |

| Блок | Источник | Общая идея | Связь |
|---|---|---|---|
| [Формулировки](https://merkurevsergei.github.io/spec-driven-development/ru/wording/quantities/) | INCOSE, ISO/IEC/IEEE 29148, NASA | Точные величины и единицы, одна мысль в предложении, запрет неопределённых слов, оговорок и местоимений | Взято |
| [Построение предложений](https://merkurevsergei.github.io/spec-driven-development/ru/wording/sentence-structure/) | W3C; учебник «Русский язык и культура речи» | Требование в форме утверждения, отказ от вопросительных предложений | Совпадает |
| [Проверка формулировок скриптом](https://merkurevsergei.github.io/spec-driven-development/ru/wording/ambiguous-expressions/) | Femmer и др. | Поиск признаков неоднозначности по словам | Совпадает |
| [Разделы документа](https://merkurevsergei.github.io/spec-driven-development/ru/format/sections/) | ГОСТ Р 2.105-2019 | Понятие элемента документа: части со своим назначением | Взято |
| [Границы объекта](https://merkurevsergei.github.io/spec-driven-development/ru/model/object-boundaries/) | Vernon; Evans | Инвариант проверяется внутри одного объекта, другой объект указан ссылкой. Термины «агрегат» и «единый язык» | Взято |
| [Ограничения и инварианты](https://merkurevsergei.github.io/spec-driven-development/ru/model/constraints/) | Meyer | Инвариант выполняется после создания объекта и после каждого метода, внутри метода допустимо временное нарушение | Совпадает |
| [Выбор по условиям](https://merkurevsergei.github.io/spec-driven-development/ru/behavior/conditions/) | DMN; Calvanese и др. | Таблица решений, выбор первой строки с истинным условием, поиск пропущенных случаев и недостижимых строк | Совпадает |
| [Отказы и компенсации](https://merkurevsergei.github.io/spec-driven-development/ru/behavior/failures/) | Garcia-Molina, Salem | Компенсация выполненных шагов в обратном порядке | Совпадает |
| [Жизненный цикл объекта](https://merkurevsergei.github.io/spec-driven-development/ru/behavior/life-cycle/) | Harel и др.; Mroczek, Ligęza | Начальное и конечное состояния, переходы по событиям, недостижимые действия | Взято |
| Подбор входных данных для тестов | ISTQB | Значения на границе и рядом с границей, отдельный тест для каждой строки таблицы решений | Совпадает |
| [Данные и вызовы](https://merkurevsergei.github.io/spec-driven-development/ru/data/names/) | — | Сравнение каждого имени с описанием реквизитов и методов | Собственное решение |
| [Примеры в спецификации](https://merkurevsergei.github.io/spec-driven-development/ru/examples/correctness/) | — | Сравнение примера с результатом правил | Собственное решение |
| [Описание под заголовком](https://merkurevsergei.github.io/spec-driven-development/ru/format/document-start/) | Standard Readme, DITA, Aggregate Design Canvas, Google, PEP 257 | Первый абзац после имени — краткое описание. У документа и типа описание обязательно, у метода рекомендовано | Взято |
| [Пустые ячейки таблицы](https://merkurevsergei.github.io/spec-driven-development/ru/format/tables/) | Broman, Woo | Пустых ячеек нет, отсутствие значения отмечают одним знаком | Совпадает |
| [Таблицы и язык выражений](https://merkurevsergei.github.io/spec-driven-development/ru/format/tables/) | — | Состав колонок, обозначения, порядок вычислений | Собственное решение |
| Этапы и настройки правил | — | «Проверка», «Случаи», «Тесты», файл `rules.ini` | Собственное решение |

## Соответствие правилам INCOSE

Номера указаны по INCOSE Guide to Writing Requirements, версия 4. Соответствие показывает общую тему, а не полное совпадение требований.

| Правило INCOSE | Правило стандарта |
|---|---|
| R4 Defined Terms | `model_term-defined-once` |
| R6 Common Units of Measure | `text_unit-is-named` |
| R7 Vague Terms | `text_no-vague-words`, `text_exact-amount` |
| R8 Escape Clauses | `text_no-escape-clauses` |
| R9 Open-ended Clauses | `text_closed-list` |
| R13 Correct Spelling | `text_spelling` |
| R16 Use of "Not" | `text_no-double-negation` |
| R24 Pronouns | `text_no-pronouns` |
| R26 Absolutes | `text_no-absolutes` |
| R30 Unique Expression | `text_no-repeats` |
| R32 Universal Qualification | `text_each-not-all` |
| R33 Range of Values | `text_range-ends` |
| R34 Measurable Performance | `text_measure-has-limit` |
| R35 Temporal Dependencies | `text_exact-time` |
| R37 Acronyms, R38 Abbreviations | `model_short-forms-explained` |

## Список источников

| Источник | Использованная часть |
|---|---|
| [INCOSE Guide to Writing Requirements](https://www.incose.org/), версия 4 | Список правил по статье Wheaton и Herber. Полный текст платный |
| [Wheaton, Herber. Digital requirements engineering with an INCOSE-derived SysML meta-model](https://arxiv.org/abs/2401.16330) | Список 42 правил и 15 характеристик INCOSE |
| [ISO/IEC/IEEE 29148:2018](https://www.iso.org/standard/72089.html), разработка требований | Критерии формулировки требований по статье Femmer и др. Полный текст платный |
| [NASA Systems Engineering Handbook, приложение C](https://www.nasa.gov/reference/system-engineering-handbook-appendix/) | Рекомендации по формулировке требований |
| [Understanding WCAG 2.2](https://www.w3.org/WAI/WCAG22/Understanding/intro), W3C | Критерий в форме утверждения, истинного или ложного |
| [Русский язык и культура речи](https://studme.org/259668/literatura/ofitsialno_delovoy_stil), учебник, глава об официально-деловом стиле | Отказ от вопросительных предложений |
| [Femmer и др. Rapid Quality Assurance with Requirements Smells](https://arxiv.org/abs/1611.08847) | Раздел о признаках неудачных требований |
| [ГОСТ Р 2.105-2019](https://protect.gost.ru/gost/details/0dd3cdfa-c15a-47b3-9e3b-4a90a43005c8), общие требования к текстовым документам | Пункт 3.1.7 |
| [Vernon. Effective Aggregate Design](https://dddcommunity.org/wp-content/uploads/files/pdf_articles/Vernon_2011_1.pdf) | Части 1 и 2 |
| [Evans. DDD Reference](https://www.domainlanguage.com/ddd/reference/) | Термины |
| [Meyer. Applying “Design by Contract”](https://se.inf.ethz.ch/~meyer/publications/computer/contract.pdf) | Определение инварианта |
| [DMN](https://www.omg.org/spec/DMN/), нотация таблиц решений | По статье Calvanese и др. |
| [Calvanese и др. Semantics and Analysis of DMN Decision Tables](https://arxiv.org/abs/1603.07466) | Статья полностью |
| [Garcia-Molina, Salem. Sagas](https://doi.org/10.1145/38713.38742) | Порядок компенсации |
| [Standard Readme](https://github.com/RichardLitt/standard-readme/blob/main/spec.md) | Часть «Short Description» |
| [OASIS DITA 1.3](https://docs.oasis-open.org/dita/dita/v1.3/os/part1-base/langRef/base/shortdesc.html) | Элемент `shortdesc` |
| [Aggregate Design Canvas](https://github.com/ddd-crew/aggregate-design-canvas) | Часть «Description» |
| [Google. API reference code comments](https://developers.google.com/style/api-reference-comments) | Описание класса и метода |
| [PEP 257. Docstring Conventions](https://peps.python.org/pep-0257/) | Раздел «What is a Docstring?» |
| [Broman, Woo. Data Organization in Spreadsheets](https://kbroman.org/dataorg/pages/no_empty_cells.html) | Страница о пустых ячейках |
| [Harel и др. Integrating Inter-Object Scenarios with Intra-object Statecharts](https://arxiv.org/abs/1911.10691) | Введение и разделы 1–2 |
| [Mroczek, Ligęza. A Note on BPMN Analysis](https://doi.org/10.15439/2014F185) | Статья полностью |
| [ISTQB Foundation Level Syllabus](https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf) | Граничные значения и таблицы решений |

## Программы для запуска на сайте

Окно с кнопкой ▶ на карточке правила использует готовые программы и словарь.

| Программа | Использованная часть | Лицензия |
|---|---|---|
| [Pyodide](https://github.com/pyodide/pyodide) | Python для браузера | MPL 2.0 |
| [pymorphy3](https://github.com/no-plagiarism/pymorphy3) и [DAWG2-Python](https://github.com/pymorphy2-fork/DAWG-Python) | Формы русских слов | MIT |
| [OpenCorpora](https://opencorpora.org) | Словарь русского языка | CC BY-SA |
