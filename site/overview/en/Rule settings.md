# Rule settings

The file `rules.ini`, which a project uses to turn rules on and off.
<!-- проверено ИИ: 26f52fd49d68 -->

The project defines which rules apply, to which documents and at which steps. The settings are in the file `rules.ini` in the folder of the specifications, next to the documents:

```ini
[rules]
all = check
# pronouns are allowed
text_no-pronouns = off

[Задача.md]
all = tests

[Заметки/*]
all = off
```

On the left is the name of a rule. It is on the card of the rule and in brackets at the end of a message. The line `all` sets the value for the rules that the same section of the file does not name. Without the file or without this line, `all = tests` applies.

On the right is the last step where a broken rule stops the work.

| Value | Check | Cases | Tests |
|---|---|---|---|
| `off` | — | — | — |
| `check` | ✓ | — | — |
| `cases` | ✓ | ✓ | — |
| `tests` | ✓ | ✓ | ✓ |

## Settings of a single document

| Section | Scope |
|---|---|
| `[rules]` | All the documents |
| `[Интеграции/*]` | The documents of a folder: `*` stands for any part of a path |
| `[Задача.md]` | One document. The path starts from the folder with `rules.ini` |

The section of a document refines `[rules]`: a line with the name of a rule changes one rule. The line `all` changes all rules and cancels the values of wider sections. A section with an exact path has priority over a section with a star.

The scripts skip a document for which all rules are off: notes and drafts can stay next to the specifications.

## Check of single documents

```text
python -m validation docs/specs
python -m validation docs/specs/Задача.md
python -m validation docs/specs/Задача.md docs/specs/Интеграции/Почта.md
```

The command `cases` takes the same arguments. For `generation` the last argument is the file to write the tests to. The script finds `rules.ini` in the folder of the document or above it.

A document uses names from other documents, so the script reads them too, but does not report errors in them. Cases and tests are created if the linked documents can be read.

## Gradual adoption

A step takes a document if at least one of its rules reaches the step. If there are no such documents, the step is off. You can put the command of a step into CI before you need it: it says that the step is off and ends without an error.

| Step | Line | Result |
|---|---|---|
| 1 | `all = off` and a few rules with the value `check` | The step “Check” uses only these rules |
| 2 | `all = check` | The step “Check” uses all rules except the rules with the mark “Checked by AI” |
| 3 | `all = cases` | Input data and answers are found too |
| 4 | `all = tests` | The file with tests is created too |

## Checks by AI

The rules `fmt_document-description-states-purpose` and `fmt_description-fits-heading` are about the meaning of the text, so a script does not check them. An AI agent reads the description and puts a mark with a fingerprint under it:

```markdown
# Зоны доставки

Коды зон доставки, по которым оператор рассчитывает стоимость доставки.
<!-- проверено ИИ: 3f9a1c07be52 -->
```

A fingerprint is a code computed from the text of the rule, the heading, and the description. For a section, it covers the nested headings too. A reader of the document does not see the mark.

The command `python -m validation` calls no AI, it only compares fingerprints.

| Situation | Result |
|---|---|
| There is a mark, and the data of the fingerprint is the same | No new check by AI is needed |
| There is a new heading with a description | The error «нужна проверка ИИ» (a check by AI is needed) |
| The rule, the heading, the description, or a nested heading of the section has changed | The error «нужна проверка ИИ» |
| The agent has found a violation | There is no mark, the description has to be rewritten |

The first command prints the rule and the descriptions that need a check by AI. The second command puts marks under good descriptions and removes old marks.

```text
python -m validation.ai todo docs/specs
python -m validation.ai record docs/specs/Доставка.md 3f9a1c07be52
```

The agent that checks a description is not the agent that wrote it. If only the text of a section changes, the script does not ask to check the description of this section again.

## Special cases

| Situation | Result |
|---|---|
| A rule is off, but cases cannot be found with this error: for example, a type is unknown | “Check” does not report the error, “Cases” and “Tests” stop and name the place |
| The rule `behavior_reachable-row` is off | No test is created for a row without suitable input data |
| The rule works at the stage “Cases”, for example `behavior_refusal-changes-nothing`, and the value is `check` | The rule is off |
| The rule is not about an entity or an external object, or its remark is a question | It works only in “Check”: `cases` and `tests` mean the same as `check` |
| An error in the name of a rule, in a value or in the path of a document | The command ends with an error |
| A rule with the mark “Checked by AI” is not named in the file | The rule is off: the line `all` does not turn on checks by AI |
| A new version brings a new rule | The line `all` decides for it |

The full list of names: [known_rules.ini](https://github.com/MerkurevSergei/spec-driven-development/blob/main/validation/known_rules.ini).
