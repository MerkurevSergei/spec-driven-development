# Specification checks and test generation

A standard for specifications in Markdown tables, from which scripts create tests. The scripts find ambiguous and wrong places in a specification and then create tests from the documents of entities.
<!-- проверено ИИ: 057e4bd543d4 -->

Start with the page [“Document format”](Document%20format.md). The origin of the rules is on the page [“Sources”](Sources.md). The scripts read specifications written in Russian. The gray line under each example is its translation.

<!-- Home -->

## How to read the card of a rule

A card shows where the rule applies and the steps that the good example has passed in an automatic run. The sign ✓ means that the step is completed, the sign — means that the step does not support this rule yet. The mark “Checked by AI” says who judges the meaning of a description, it does not confirm a check of the example.

An **error** makes the check fail in CI. A **question** marks a possibly ambiguous place, and a person decides. A remark about the wording is a question. The mark **Checked by AI** is for rules about the meaning of a text: an [AI agent](Rule%20settings.md#checks-by-ai) checks them. A project can turn off any rule in the [settings](Rule%20settings.md).
