# Validation

Three scripts read a specification before the tests are generated. They read Russian text.

| Script | Reads | Finds |
|---|---|---|
| Wording | The text of any document. In an object document, only comments and descriptions | Words that two people understand differently |
| Algorithm | A document with `**Вход:**`, steps and `**Выход:**` | Missing cases, values from nowhere, examples that contradict the rules |
| Object | A folder of documents with `## Техническое соответствие` | What stops the test generator. It runs the generator without writing the tests |

```sh
pip install -r validation/requirements.txt
python -m validation <folder>
```

An **error** makes the exit code 1. Wording reports errors only in an algorithm, elsewhere every remark is a question. A **question** is for the author to answer and does not change the exit code.

Keep algorithms and objects in separate folders: the generator accepts only object documents.

```
Отправка.md: error: 2.2 Метка: местоимение «его»: назвать предмет: Сложить его с зоной. [no-pronouns]
```

The name in brackets is the name of the check. Search for it: `wording.py` or `algorithm.py` has the rule, `catalog/` has the example. The generator does not name its errors yet, so "Object" prints no name.

Every check, with a bad and a good example, is in the [catalog](https://merkurevsergei.github.io/spec-driven-development/). Its source is `catalog/`: the tests run every example, so an example can't disagree with its script.
