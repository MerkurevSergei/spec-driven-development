"""Checks of the document of an object, in the order of the document."""

from __future__ import annotations

from dataclasses import replace

from validation.catalog import object_data, object_document, object_methods
from validation.catalog.model import Check

# A card says where its rule works. The other rules are about data or tables of methods, only an entity has them
OF_EXTERNAL_TOO = frozenset(
    [
        "fmt_required-sections",
        "fmt_known-sections",
        "fmt_section-order",
        "fmt_known-subsections",
        "fmt_heading-levels",
        "fmt_one-table-per-part",
        "fmt_text-in-tables",
        "fmt_data-table-columns",
        "fmt_table-full-rows",
        "fmt_table-no-empty-cells",
        "fmt_known-properties",
        "fmt_known-document-kind",
        "model_module-is-named",
        "model_module-exists",
        "fmt_type-description",
        "fmt_method-description",
        "model_code-in-technical-part",
        "fmt_link-file-exists",
        "fmt_link-heading-exists",
        "fmt_linked-heading-is-unique",
        "fmt_no-html-anchors",
        "fmt_no-links-to-changes",
        "fmt_method-header-brackets",
        "fmt_capital-names",
        "data_parameter-has-type",
        "model_known-types",
        "model_number-has-size",
        "model_type-link-exists",
        "model_no-limit-on-parameter",
        "model_no-repeated-names",
        "model_method-names-unique",
        "model_object-described-once",
        "model_type-one-document",
        "model_type-one-heading",
        "model_value-list-once",
        "fmt_enum-property-name",
        "data_property-value-fits-type",
    ]
)
OF_CHANGES = frozenset(
    [
        "fmt_change-in-own-folder",
        "fmt_change-names-its-place",
        "fmt_change-action",
        "fmt_change-target-exists",
        "fmt_change-moved-rows-removed",
        "fmt_change-done-removed",
        "fmt_change-new-version-folder",
    ]
)


def _where(check: Check) -> Check:
    where = "described" if check.id in OF_EXTERNAL_TOO else "change" if check.id in OF_CHANGES else ""
    return replace(check, where=check.where or where)


CHECKS = [*map(_where, (*object_document.CHECKS, *object_data.CHECKS, *object_methods.CHECKS))]
