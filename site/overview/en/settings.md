# Settings

The project decides which rules work, for which documents and how far they go. The settings are in the file `rules.ini` in the folder of the specifications, next to the documents:

```ini
[rules]
all = check
# pronouns are fine in descriptions
no-pronouns = off

[Задача.md]
all = tests

[Заметки/*]
all = off
```

On the left is the name of a rule: it is on the card of the rule and in brackets at the end of a message. The line `all` is for all the other rules. Without the file or without this line, `all = tests` works.

On the right is one word: the last step where a broken rule stops the work.

| Word | Check | Cases | Tests |
|---|---|---|---|
| `off` | — | — | — |
| `check` | ✓ | — | — |
| `cases` | ✓ | ✓ | — |
| `tests` | ✓ | ✓ | ✓ |

## A document with its own settings

| Section | What it is about |
|---|---|
| `[rules]` | All the documents |
| `[Интеграции/*]` | The documents of a folder: `*` stands for any part of a path |
| `[Задача.md]` | One document. The path starts from the folder with `rules.ini` |

The section of a document makes `[rules]` more exact: a line with the name of a rule changes one rule. The line `all` changes all of them: what wider sections say about rules does not work any more. A section with an exact path is stronger than a section with a star.

The scripts skip a document with the line `all = off`: notes and drafts can stay next to the specifications.

## Check one document

```text
python -m validation docs/specs
python -m validation docs/specs/Задача.md
python -m validation docs/specs/Задача.md docs/specs/Интеграции/Почта.md
```

The commands `cases` and `generation` take the same. The script finds `rules.ini` in the folder of the document or above it.

A document uses names from other documents, so the script reads them too. But it does not show their mistakes. Cases and tests come out if the linked documents can be read.

## Start step by step

A step takes a document if at least one of its rules reaches the step. If there are no such documents, the step is off. You can put the command of a step into CI before you need it: it says that the step is off and ends without an error.

| Step | Line | What works |
|---|---|---|
| 1 | `all = off` and a few rules with the word `check` | “Check” looks only at these rules |
| 2 | `all = check` | “Check” looks at all the rules |
| 3 | `all = cases` | Inputs and answers are picked too |
| 4 | `all = tests` | The file with tests is written too |

## Good to know

| Case | What happens |
|---|---|
| A rule is off, but cases cannot be picked without this place: for example, a type is unknown | “Check” says nothing, “Cases” and “Tests” stop and name the place |
| The rule `reachable-row` is off | A row without an input has no test |
| The rule is not about an object, or its remark is a question | It works only in “Check”: `cases` and `tests` mean the same as `check` |
| A typo in the name of a rule, in a word or in the path of a document | The command ends with an error |
| A new version brings a new rule | The line `all` decides for it |

All the names in one list: [known_rules.ini](https://github.com/MerkurevSergei/spec-driven-development/blob/main/validation/known_rules.ini).
