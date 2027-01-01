"""A term is defined in one document and there one time."""

from __future__ import annotations

from validation.page import Answer, Others, Page, bold_names


def check(page: Page, others: Others) -> Answer:
    own, remarks = page.defined, []
    for other, text in others.texts.items():
        defined = {term.lower() for term in bold_names(text)}
        for term in [
            page.name,
            *own,
        ]:  # an object can have the name of a term: its document has no bold definition
            if term.lower() in defined or (term != page.name and term.lower() == other.lower()):
                remarks.append(f"«{term}» определено и в документе «{other}»")
    for term in dict.fromkeys([page.name, *own]):
        if sum(one.lower() == term.lower() for one in bold_names(page.text)) > 1:
            remarks.append(f"«{term}» определено в документе дважды")
    return Answer(len(own) + 1, remarks)
