# Validation

Two scripts read a specification before the tests are generated. They only read it: nothing is executed. They read Russian text.

A general rule, for any document, is one file with its name in `wording/` or in `js/rules/`. All of them have the same input, a page and its neighbours, and the same output, `{places, remarks}`: how many places the rule has read and what it says. `page.py` describes both. A new file in the folder is a new rule, no list needs a change. The files in `js/rules/` are written in JavaScript, and `javascript.py` runs them with Node.js. They need no neighbours and read the text as it is in the file. The rules in Python read it without blocks of code and with every paragraph in one line. `phrases.py` holds what two rules know together: a rule never imports another rule.

| Script | Reads | Finds |
|---|---|---|
| Wording | The text of any document. In an object document, only descriptions: the paragraph under a heading and the column `Описание`. Questions of the author are found in the whole object document and in proposed changes | Words that two people understand differently |
| Object | A folder of documents with `## Техническое соответствие` | Sections, tables, types and expressions that are written wrong. Asks about what is forgotten: a state without a way in, an empty field, an undo that misses something |

```sh
pip install -r validation/requirements.txt
python -m validation <folder or documents>
```

A project that keeps its texts outside of files installs the scripts as a package and calls `wording.check(name, text, rest)`:

```sh
pip install https://github.com/MerkurevSergei/spec-driven-development/archive/<commit>.tar.gz
```

`pip` keeps the installed package while its version is the same. After a change of the commit, use a new environment or `pip install --force-reinstall --no-deps <address>`.

The rules in JavaScript are called with `javascript.check(text, only={"fmt_document-starts-with-title"})`. They need Node.js: the one of the system, or the package from `spec-validation[node] @ <the same address>`.

To show the settings to people, take the rules from `rules.all_rules()`: section, title, level, kinds of documents and the address of the card. `read_settings(folder, paths_of_documents).of(path).choice(id)` tells what `rules.ini` says about a rule: `on`, `off` or `unset`, when only `all` works for it.

An **error** makes the exit code 1. Every remark about the wording is a question. A **question** is for the author to answer and does not change the exit code.

The meaning of a text is checked by an AI agent, and a mark under the text keeps the answer: see `ai.py` and [Settings](../site/overview/en/Rule%20settings.md). `choice` says `unset` about such a rule when `rules.ini` does not name it, and then the rule is off.

Some mistakes show only when the rules run: a row that never happens, a rule that never ends. They are found in the next step, `python -m cases <folder>`.

A document that is not an object, next to objects, gets a remark from "Object": turn its rules off.

```
Отправка.md: question: местоимение «его»: назвать предмет: Курьер привозит его покупателю. [text_no-pronouns]
```

The name in brackets is the name of the check. Search for it: the file of a rule about wording has its name, `wording/text_no_pronouns.py`. For "Object", one of `document.py`, `markdown.py`, `expressions.py`, `names.py` and `questions.py` has the rule, `catalog/` has the example.

A project turns rules off, for all documents or for one, in `rules.ini` in the folder of its specifications: see [Settings](../site/overview/en/Rule%20settings.md). `known_rules.ini` lists all the names. `rules.json` has their titles. `python -m validation.catalog` writes both, do not edit them by hand.

The standard checks its own texts in the same way: `python -m validation.catalog.own`. `catalog/pages.py` makes a document of every page of the site, `site/overview/<language>/rules.ini` holds the decisions, and the site shows the answer of the check.

Every check, with a bad and a good example, is in the [catalog](https://merkurevsergei.github.io/spec-driven-development/). Its source is `catalog/`, and `catalog/sections.py` says where each rule stands: by the question that it answers, not by the script. The tests run every example, so an example can't disagree with its script. The marks Check, Cases and Tests come from the same run: `catalog/steps.py` sends every good example through the three steps.

The button ▶ on the card of a rule runs these scripts in the browser with [Pyodide](https://pyodide.org). `catalog/live.py` checks one text, `catalog/pack.py` packs the scripts and the dictionary. A rule from `js/rules/` runs on the page without Python.
