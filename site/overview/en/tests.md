# Which tests you get

Neither a person nor an AI writes the tests of the rules. The generator writes them, and the specification computes the expected result.

## Which test comes from what

| What is in the document | Which test |
|---|---|
| Fields | The object is created with exactly these fields: type, required or not, default value. Then it is read back without losses |
| Enum | The code has the same values in the same order |
| Technical part | The module has a class with the name of the object |
| Row of a decision table | An input on which exactly this row works. The fields and the answer are compared; for `Ошибка «текст»`, a refusal with this text |
| Step table | One run with all steps. One run for each step that can be skipped. One run with a failure at each step that has something to undo before it |
| Example | The same as for a row, but the input comes from the example |
| Limit or invariant | For each method that can break it, an input on which it would break. The test expects the error and unchanged fields. If a method cannot break the rule, there is no test |
| External object | It has no tests of its own. In the tests of other objects a record of calls stands in its place |

## Which input is picked

The generator tries values and takes the first input that fits.

| What | Where the values come from |
|---|---|
| A field that affects nothing | Its default. Without one: `null` for an optional field, otherwise the name of the field for a string, zero, false, the date of the test, an empty list, the first value of an enum, a nested object with its defaults |
| A number with a limit | The allowed number nearest to zero |
| A field from a condition | Also the numbers of the condition and their neighbors |
| A field that an action or the answer reads | It is tried in the same way. A date also gets the day before the date of the test |

States that break a limit or an invariant are skipped. If several inputs fit, the choice is this:

| Where | Which input is better | Why |
|---|---|---|
| Decision table | With fewer zeros, empty values and first values of enums | `Сумма * 0.1` (sum) gives 0 for the sum 0, and the code `return 0` would pass |
| Step table | Where earlier steps change the condition and where a number stands on the edge | The test catches a check at the wrong moment and `>` instead of `≥` |

If no input is found, generation stops and names the row. The row is useless or it needs an [example](methods.md#examples).

## Names

| What the test checks | Name |
|---|---|
| Table of data | `test_<Object>_<Section>` |
| Rule of a method | `test_<Object>_<Method>_<Rule>` |
| Example | the same and `_примерN` (example) |
| Steps | the same and `_ВсеШаги` (all steps), `_Без<Rule>` (without), `_СбойНаШаге<N>` (failure at step) |
| Limit | the same and `_Нарушение<Field>` (violation), with a number if there are several conditions |
| Invariant | the same and `_Нарушение<Rule>` |

Tests are grouped into classes: `Тест_<Object>` for data and `Тест_<Object>_<Method>` for a method. The description of a test has three lines: the rule, the picked input, the expected result. When a test fails, you see which rule is broken without reading the code.

## Test harness

The only test code that is written by hand: the file `тест_обвязка.py`. It connects the tests with the code of the project. A ready one is [in the example](https://github.com/MerkurevSergei/spec-driven-development/blob/main/пример/tests/тест_обвязка.py).

| Function | What it does |
|---|---|
| `создать(Объект, значения)` (create) | Creates an object with these fields. Values of enums come as names, links as ready objects |
| `прочитать(объект)` (read) | Returns the fields as a dictionary. Values of enums as names, linked objects as nested dictionaries, external objects are skipped |
| `класс(Объект)` (class) | The class of an object or an enum in the code |
| `значения_перечисления(Имя)` (enum values) | The names of the values in the order of the code |
| `сейчас(момент)` (now) | Replaces `Сейчас` |
| `сбой_на_шаге(Объект, Метод, N)` (failure at step) | A context in which step N fails with the exception `Сбой`. After undoing, the method passes it on |
| `внешний(Объект, журнал)` (external) | An object in place of the external one. It adds each call to the common list of the test: object, method, parameters |

The harness creates, reads and replaces. It knows no rules and checks nothing.
