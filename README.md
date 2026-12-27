# Strict Spec-Driven Development

[Русский](README.ru.md)

**Check the spec. Generate the tests.** Write a specification that its owner can read without code and a machine can read without guessing.

1. **Write** a document for each object: fields, enums, and methods as decision tables.
2. **Validate** it. Vague words, open lists and missing cases are reported before anything is generated.
3. **Generate** the tests, one for every rule. The expected result is computed from the spec, so it can't be adjusted to fit the code.
4. **Run CI.** Green means the spec and the code agree.

The standard, its keywords and the validated text are in Russian. The [catalog of checks](https://merkurevsergei.github.io/spec-driven-development/) is in English and Russian, with a translation under every example.

| What | Where |
|---|---|
| The standard (in Russian) | [стандарт/00-Обзор.md](стандарт/00-Обзор.md) |
| Validation scripts | [validation/](validation/README.md): `python -m validation <specs folder>` |
| Test generator | [генератор/](генератор/): `python -m генератор <specs folder> <test file>` |
| Working example: a spec, its code and the generated tests | [пример/](пример/README.md) |
| How to add it to a project and to CI (in Russian) | [Подключение-к-проекту.md](Подключение-к-проекту.md) |
| Releases | [CHANGELOG.md](CHANGELOG.md) |

## Try it

Python 3.10 or later.

```sh
pip install -r validation/requirements.txt
python -m validation пример/спеки
python -m генератор пример/спеки пример/tests/test_по_спецификации.py
cd пример && python -m unittest discover -s tests -t .
```
