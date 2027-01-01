# Project requirements

The requirements for code and tests that make it possible to check the code of a project against the specification.
<!-- проверено ИИ: b4d9c992a628 -->

The scripts do not check these requirements. The members of the project and CI do.

## Code

| Requirement | Reason |
|---|---|
| The names in the code are the same as in the specification: the class `Заказ`, the field `ДатаОплаты`, the method `Оплатить`, the value `Оплачен` | The tests call the code by the names of the specification |
| Steps of a method must be separate in the code, for example each step is its own method | Otherwise `сбой_на_шаге` cannot make one step fail |
| An object with the row `Хранение` (storage) stores all its fields | After a restart and a new version it loads with the same values |
| What is not stored is a method or a field of an object without storage | The document shows which data is kept after a restart |
| To rename or remove a stored field, or to change its type, add the method `ПриОбновлении()` (on update) | Otherwise the old data is lost |

## Tests

| Requirement | Reason |
|---|---|
| The file with the generated tests is not edited and not kept in git | CI writes it again on each run |
| A test of infrastructure or an external service has the mark `@internal("reason")` | Such a test does not check a rule of the specification |
| A test of a rule written by hand has the mark `@spec("Object#Rule")` | The mark names the checked rule. Such a test is needed if neither the search nor an example gives the input |
| The run fails if the share of executed lines is below the threshold | A line that no test runs may have no rule in the specification |
| The threshold is kept in one file and does not go down | When coverage grows, the same change raises the threshold |

How to add the generator and CI: [“Подключение к проекту”](https://github.com/MerkurevSergei/spec-driven-development/blob/main/Подключение%20к%20проекту.md) (in Russian).
