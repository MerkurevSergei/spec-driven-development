# Rules of a project

The scripts will not see this: people and the CI of the project take care of it.

## Code

| Rule | Why |
|---|---|
| The code uses the same names, letter for letter: the class `Заказ`, the field `ДатаОплаты`, the method `Оплатить`, the value `Оплачен` | The tests call the code by the names of the specification |
| Steps of a method can be separated in the code, for example each step is its own method | Otherwise `сбой_на_шаге` cannot make one step fail |
| An object with the row `Хранение` (storage) stores all its fields | After a restart and a new version it loads with the same values |
| What is not stored is a method or a field of an object without storage | The document shows what survives a restart |
| To rename or remove a stored field, or to change its type, add the method `ПриОбновлении()` (on update) | Otherwise the old data is lost |

## Tests

| Rule | Why |
|---|---|
| The file with the generated tests is not edited and not kept in git | CI writes it again on each run |
| A test of infrastructure or an external service has the mark `@internal("reason")` | It is clear that this is not a test of a rule |
| A test of a rule written by hand has the mark `@spec("Object#Rule")` | It is clear which rule it checks. Rarely needed: when neither the search nor an example can reach the input |
| The run fails if the share of executed lines is below the threshold | A line that no test runs is code without a rule |
| The threshold is kept in one file and only grows | When coverage grows, the same change raises the threshold |

How to add the generator and CI: [“Подключение к проекту”](https://github.com/MerkurevSergei/spec-driven-development/blob/main/Подключение-к-проекту.md) (in Russian).
