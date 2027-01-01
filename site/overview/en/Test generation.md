# Test generation

The set of tests, the choice of input data, and the functions of the test harness: everything a developer needs to check the code against the specification.
<!-- проверено ИИ: aa491c60abf3 -->

The generator creates the tests of the rules. It computes the expected result from the specification.

## Set of tests

| Part of the document | Test |
|---|---|
| Fields | The object is created with exactly these fields: type, required or not, default value. Then it is read back, and the values must be the same |
| Enum | The code has the same values in the same order |
| Technical part | The module has a class with the name of the object |
| Row of a decision table | An input on which exactly this row works. The fields and the answer are compared; for `Ошибка «текст»`, a refusal with this text |
| Step table | One run with all steps. One run for each step that can be skipped. One run with a failure at each step that has something to undo before it |
| Example | The same as for a row, but the input comes from the example |
| Constraint or invariant | For each method that can break it, an input on which it would break. The test expects the error and unchanged fields. If there is no such input, there is no test |
| External object | It has no tests of its own. In the tests of entities a record of calls stands in its place |

## Choice of input data

The generator tries sets of values, at most 5 000 in one search, and takes one that fits.

| Data | Source of values |
|---|---|
| A field that does not affect the result | Its default. Without one: `null` for an optional field, otherwise the name of the field for a string, zero, false, the date of the test, an empty list, the first value of an enum, a nested object with its defaults |
| A number with a constraint | The allowed number nearest to zero |
| A field from a condition | Also the numbers of the condition and their neighbors |
| A field that an action or the answer reads | It is tried in the same way. A date also gets the day before the date of the test |

States that break a constraint or an invariant are skipped. If several sets fit, the generator chooses by this table:

| Table | Preferred set | Reason |
|---|---|---|
| Decision table | With fewer zeros, empty values and first values of enums | `Сумма * 0.1` (sum) gives 0 for the sum 0, and the test would not find the wrong code `return 0` |
| Step table | With a condition that earlier steps change and a number equal to the limit | The test finds a check at the wrong moment and `>` instead of `≥` |

If no data fits, generation stops and names the row. The row is not needed, or it requires an [example](Methods%20and%20expressions.md#examples).

## Names of tests

| What is checked | Name |
|---|---|
| Table of data | `test_<Object>_<Section>` |
| Rule of a method | `test_<Object>_<Method>_<Rule>` |
| Example | `test_<Object>_<Method>_<Rule>_пример<N>` (example) |
| Steps | `test_<Object>_<Method>_ВсеШаги` (all steps), `test_<Object>_<Method>_Без<Rule>` (without), `test_<Object>_<Method>_СбойНаШаге<N>` (failure at step) |
| Constraint | `test_<Object>_<Method>_Нарушение<Field>` (violation). If the field has several conditions, a number stands at the end |
| Invariant | `test_<Object>_<Method>_Нарушение<Rule>` |

Tests are grouped into classes: `Тест_<Object>` for data and `Тест_<Object>_<Method>` for a method. The description of a test holds the rule, the chosen input and the expected result. It shows the broken rule without reading the code.

## Test harness

Only the file `тест_обвязка.py` is written by hand. It connects the tests with the code of the project. A ready one is [in the example](https://github.com/MerkurevSergei/spec-driven-development/blob/main/пример/tests/тест_обвязка.py).

| Function | Purpose |
|---|---|
| `создать(Объект, значения)` (create) | Creates an object with these fields. Values of enums come as names, links as ready objects |
| `прочитать(объект)` (read) | Returns the fields as a dictionary. Values of enums as names, linked objects as nested dictionaries, external objects are skipped |
| `класс(Объект)` (class) | The class of an object or an enum in the code |
| `значения_перечисления(Имя)` (enum values) | The names of the values in the order in which the code declares them |
| `сейчас(момент)` (now) | Replaces `Сейчас` |
| `сбой_на_шаге(Объект, Метод, N)` (failure at step) | A context in which step N fails with the exception `Сбой`. After undoing, the method passes it on |
| `внешний(Объект, журнал)` (external) | An object in place of the external one. It adds each call to the common list of the test: object, method, parameters |

The harness creates, reads and replaces objects. It holds no rules and no checks.
