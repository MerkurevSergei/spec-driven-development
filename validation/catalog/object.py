"""Checks of the document of an object, in the order of the document."""

from __future__ import annotations

from dataclasses import replace

from validation.catalog import object_data, object_document, object_methods
from validation.catalog.model import Check

# A card says where its rule works. The other rules are about data or tables of methods, only an entity has them
OF_EXTERNAL_TOO = frozenset(
    [
        "required-sections",
        "known-sections",
        "section-order",
        "known-subsections",
        "heading-levels",
        "one-table-per-part",
        "text-in-tables",
        "field-columns",
        "full-rows",
        "no-empty-cells",
        "known-properties",
        "known-kind",
        "module-is-named",
        "module-exists",
        "document-description",
        "type-description",
        "method-description",
        "code-in-technical-part",
        "link-file-exists",
        "link-heading-exists",
        "linked-heading-is-unique",
        "no-html-anchors",
        "no-links-to-changes",
        "method-header",
        "capital-names",
        "typed-parameters",
        "known-types",
        "sized-number",
        "link-target-exists",
        "no-limit-on-parameter",
        "no-repeated-names",
        "unique-methods",
        "object-once",
        "one-type-one-document",
        "one-type-one-heading",
        "one-list-once",
        "list-property-name",
        "list-property-type",
    ]
)
OF_CHANGES = frozenset(
    [
        "change-file-place",
        "change-names-its-place",
        "change-action",
        "change-target-exists",
        "moved-rows-are-removed",
        "empty-change-is-removed",
        "new-version-file",
    ]
)


def _where(check: Check) -> Check:
    where = "described" if check.id in OF_EXTERNAL_TOO else "change" if check.id in OF_CHANGES else ""
    return replace(check, where=check.where or where)


CHECKS = [*map(_where, (*object_document.CHECKS, *object_data.CHECKS, *object_methods.CHECKS))]
