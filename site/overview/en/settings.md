# Settings

The project decides which rules work and how far they go. The settings are in the file `rules.ini` in the folder of the specifications, next to the documents:

```ini
[rules]
all = check
# pronouns are fine in descriptions
no-pronouns = off
steps-in-order = cases
```

On the left is the name of a rule: it is on the card of the rule and in brackets at the end of a message. The line `all` is for every rule that is not in the file. Without the file or without this line, `all = tests` works.

On the right is one word: the last step where a broken rule stops the work.

| Word | Check | Cases | Tests |
|---|---|---|---|
| `off` | — | — | — |
| `check` | ✓ | — | — |
| `cases` | ✓ | ✓ | — |
| `tests` | ✓ | ✓ | ✓ |

## Start step by step

A step runs if at least one rule reaches it. You can put the command of a step into CI before you need it: it says that the step is off and ends without an error.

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
| A rule of “Wording” or “Algorithm” | It works only in “Check”: `cases` and `tests` mean the same as `check` |
| A name or a word has a typo | The command ends with an error |
| A new version brings a new rule | The line `all` decides for it |

All the names in one list: [known_rules.ini](https://github.com/MerkurevSergei/spec-driven-development/blob/main/validation/known_rules.ini).
