# Strict Spec-Driven Development

[Русский](README.ru.md)

**Check the spec. Generate the tests.** The standard sets the format of a specification: tables in Markdown that the owner of the project reads without knowing the code.
<!-- проверено ИИ: 7030343b9c66 -->

1. **Write** a document for each object: fields, enums, and methods as decision tables.
2. **Validate** it. Vague words, open lists and missing cases are reported before anything is generated.
3. **Generate** the tests, one for every rule of an entity. The expected result is computed from the spec, so it can't be adjusted to fit the code.
4. **Run CI.** Green means that the code gives the expected result in every case that was checked.

The keywords of the standard and the validated text are in Russian. The [site](https://merkurevsergei.github.io/spec-driven-development/) is in English and Russian, with a translation under every example.

| What | Where |
|---|---|
| The standard: how to write a specification | [Overview](https://merkurevsergei.github.io/spec-driven-development/overview/document/), its text is in [site/overview/en/](site/overview/en/Document%20format.md) |
| The standard: all rules with examples | [Catalog](https://merkurevsergei.github.io/spec-driven-development/), its source is [validation/catalog/](validation/catalog/) |
| Step 1. Check: is the spec written right | [validation/](validation/README.md): `python -m validation <specs folder>` |
| Step 2. Cases: an input and an expected result for every rule of an entity | [cases/](cases/): `python -m cases <specs folder>` prints them |
| Step 3. Tests: the cases as a Python file | [generation/](generation/): `python -m generation <specs folder> <test file>` |
| Working example: a spec, its code and the generated tests | [пример/](пример/README.md) |
| How to add it to a project and to CI (in Russian) | [Подключение к проекту.md](Подключение%20к%20проекту.md) |
| Releases | [CHANGELOG.md](CHANGELOG.md) |

Every step reads only the result of the step before it. `python -m generation` checks the tables of entities, picks the cases and writes the tests. Only `python -m validation` checks the wording.

## Try it

Python 3.10 or later and Node.js 18 or later.

```sh
pip install -r validation/requirements.txt
python -m validation пример/спеки
python -m generation пример/спеки пример/tests/test_по_спецификации.py
cd пример && python -m unittest discover -s tests -t .
```
