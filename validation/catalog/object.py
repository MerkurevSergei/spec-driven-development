"""Checks of the document of an object, in the order of the document."""

from __future__ import annotations

from validation.catalog import object_data, object_document, object_methods

GROUPS = [*object_document.GROUPS, *object_data.GROUPS, *object_methods.GROUPS]
