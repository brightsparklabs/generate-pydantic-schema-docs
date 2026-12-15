"""
Tests for render_ascii_docs method.
________________________________________________________________________________

Created by brightSPARK Labs
www.brightsparklabs.com
"""

from os import mkdir, chmod

# ------------------------------------------------------------------------------
# IMPORTS
# ------------------------------------------------------------------------------


import pytest

from generate_pydantic_schema_docs.exceptions import RenderingError
from generate_pydantic_schema_docs.render_ascii_docs import render_ascii_docs
from generate_pydantic_schema_docs.tests.conftest import (
    SAMPLE_MODEL_CONTEXT,
    SELF_REFERENCE_MODEL_CONTEXT,
    ALL_TYPE_MODEL_CONTEXT,
)

# ------------------------------------------------------------------------------
# TESTS
# ------------------------------------------------------------------------------


def test_render_ascii_docs(tmp_path):
    docs = render_ascii_docs(SAMPLE_MODEL_CONTEXT, tmp_path / "docs")
    assert [path.name for path in docs] == ["samplemodel.adoc"]
    content: str = ""
    with open(docs[0], "r", encoding="utf-8") as file:
        content = file.read()

    assert (
        content
        == """
= SampleModel

Sample model description.

== Fields

`name` (`string`)::

+
.Examples
* `name1`
* `name2`


`desc` (`string` | `None`), Default = `None`::
desc field docstring
`array` (`array`[`string`(`date-time`) | `array`[`integer`]])::
list type field
+
.Constraints
* Minimum length: `3`

"""
    )


def test_render_ascii_docs_self_reference(tmp_path):
    docs = render_ascii_docs(SELF_REFERENCE_MODEL_CONTEXT, tmp_path / "docs")
    assert [path.name for path in docs] == ["selfreferencemodel.adoc"]
    content: str = ""
    with open(docs[0], "r", encoding="utf-8") as file:
        content = file.read()

    assert (
        content
        == """
= SelfReferenceModel


== Fields

`name` (`string`)::

`reference` (xref:selfreferencemodel.adoc[`SelfReferenceModel`])::

"""
    )


def test_render_ascii_docs_all_types(tmp_path):
    docs = render_ascii_docs(ALL_TYPE_MODEL_CONTEXT, tmp_path / "docs")
    assert [path.name for path in docs] == ["alltypemodel.adoc"]
    content: str = ""
    with open(docs[0], "r", encoding="utf-8") as file:
        content = file.read()

    assert (
        content
        == """
= AllTypeModel


== Fields

`basic` (`string` | `integer` | `array`[`string`] | `dict`[`array`[`string`][`Any`] (Minimum length: `2`) (Maximum length: `2`)] | `array`[`string`] | `boolean` | `string`(`binary`) | `None`)::

`other` (`string`(`ipv4`) | `string`(`uuid`) | `string`(`'literal'`) | `string`(`path`))::

`reference` (`EnumType`[`'one'`, `'two'`] | xref:samplemodel.adoc[`SampleModel`])::

`validation_alias` (`string` | `integer`)::

+
.Constraints
* Maximum length: `98`
* Maximum decimal places: `97`
* Maximum digits: `99`
* Must be a multiple of: `2`

"""
    )


def test_render_ascii_docs_dict_any(tmp_path):
    context = {
    "DictAnyTest": {
        "title": "DictAnyTest",
        "description": "Ensure dict[str, Any] is rendered with Any typing.",
        "fields": [
            {
                "name": "any_dict",
                "required": True,
                "description": "The any dict.",
                "type": "object",
                "additionalProperties": True
            },
        ],
        "defs": {},
    },
}
    docs = render_ascii_docs(context, tmp_path / "docs")
    assert [path.name for path in docs] == ["dictanytest.adoc"]
    content: str = ""
    with open(docs[0], "r", encoding="utf-8") as file:
        content = file.read()

    assert content == """
= DictAnyTest

Ensure dict[str, Any] is rendered with Any typing.

== Fields

`any_dict` (`dict`[`Any`])::
The any dict.
"""


def test_render_ascii_docs_empty(tmp_path):
    docs = render_ascii_docs({}, tmp_path / "docs")
    assert docs == []


def test_render_ascii_docs_read_only(tmp_path):
    path = tmp_path / "read-only"
    mkdir(path)
    chmod(path, 0o555)
    with pytest.raises(
        RenderingError,
        match="^Failed to render AsciiDoc for SampleModel: \\[Errno 13\\] Permission denied:",
    ):
        render_ascii_docs(SAMPLE_MODEL_CONTEXT, path)
