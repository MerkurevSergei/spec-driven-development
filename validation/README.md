# Validation

Three scripts read a specification before the tests are generated. They only read it: nothing is executed. They read Russian text. The rules in `js/rules/` are written in JavaScript, and `javascript.py` runs them with Node.js.

| Script | Reads | Finds |
|---|---|---|
| Wording | The text of any document. In an object document, only comments and descriptions. Questions of the author are found in the whole object document and in proposed changes | Words that two people understand differently |
| Algorithm | A document with `**Вход:**`, steps and `**Выход:**` | Missing cases, values from nowhere, examples that contradict the rules |
| Object | A folder of documents with `## Техническое соответствие` | Sections, tables, types and expressions that are written wrong. Asks about what is forgotten: a state without a way in, an empty field, an undo that misses something |

```sh
pip install -r validation/requirements.txt
python -m validation <folder or documents>
```

A project that keeps its texts outside of files installs the scripts as a package and calls `wording.check` and `algorithm.check` with the text:

```sh
pip install https://github.com/MerkurevSergei/spec-driven-development/archive/<commit>.tar.gz
```

The rules in JavaScript are called with `javascript.check(text, only={"title-first"})`. They need Node.js: the one of the system, or the package from `spec-validation[node] @ <the same address>`.

To show the settings to people, take the rules from `rules.all_rules()`: section, title, level, kinds of documents and the address of the card. `read_settings(folder, paths_of_documents).of(path).choice(id)` tells what `rules.ini` says about a rule: `on`, `off` or `unset`, when only `all` works for it.

An **error** makes the exit code 1. Wording reports errors only in an algorithm, elsewhere every remark is a question. A **question** is for the author to answer and does not change the exit code.

Some mistakes show only when the rules run: a row that never happens, a rule that never ends. They are found in the next step, `python -m cases <folder>`.

Algorithms and objects can be in one folder: the next steps skip algorithms. A document that is neither of them, next to objects, gets a remark from "Object": turn its rules off.

```
Отправка.md: error: 2.2 Метка: местоимение «его»: назвать предмет: Сложить его с зоной. [no-pronouns]
```

The name in brackets is the name of the check. Search for it: `wording.py`, `algorithm.py` or, for "Object", one of `document.py`, `markdown.py`, `expressions.py`, `names.py` and `questions.py` has the rule, `catalog/` has the example.

A project turns rules off, for all documents or for one, in `rules.ini` in the folder of its specifications: see [Settings](../site/overview/en/settings.md). `known_rules.ini` lists all the names. `rules.json` has their titles. `python -m validation.catalog` writes both, do not edit them by hand.

Every check, with a bad and a good example, is in the [catalog](https://merkurevsergei.github.io/spec-driven-development/). Its source is `catalog/`, and `catalog/sections.py` says where each rule stands: by the question that it answers, not by the script. The tests run every example, so an example can't disagree with its script. The marks Check, Cases and Tests come from the same run: `catalog/steps.py` sends every good example through the three steps.

The button ▶ on the card of a rule runs these scripts in the browser with [Pyodide](https://pyodide.org). `catalog/live.py` checks one text, `catalog/pack.py` packs the scripts and the dictionary. A rule from `js/rules/` runs on the page without Python.
