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
from generate_pydantic_schema_docs.generate_jinja2_context import \
    generate_jinja2_context
from generate_pydantic_schema_docs.generate_json_schema import \
    generate_json_schema
from generate_pydantic_schema_docs.render_ascii_docs import render_ascii_docs
from generate_pydantic_schema_docs.tests.conftest import (
    SAMPLE_MODEL_CONTEXT,
    SELF_REFERENCE_MODEL_CONTEXT,
    AllTypeModel,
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

    assert content == """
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
`array` (`array`[`string`(`date-time`) | `array`[`integer`]] (Minimum length: 3) )::
list type field
"""


def test_render_ascii_docs_self_reference(tmp_path):
    docs = render_ascii_docs(SELF_REFERENCE_MODEL_CONTEXT, tmp_path / "docs")
    assert [path.name for path in docs] == ["selfreferencemodel.adoc"]
    content: str = ""
    with open(docs[0], "r", encoding="utf-8") as file:
        content = file.read()

    assert content == """
= SelfReferenceModel


== Fields

`name` (`string`)::

`reference` (xref:selfreferencemodel.adoc[`SelfReferenceModel`])::

"""


def test_render_ascii_docs_all_types(tmp_path):
    json = generate_json_schema([AllTypeModel])
    context = generate_jinja2_context(json)
    docs = render_ascii_docs(context, tmp_path / "docs")
    assert [path.name for path in docs] == ["alltypemodel.adoc"]


def test_render_ascii_docs_empty(tmp_path):
    docs = render_ascii_docs({}, tmp_path / "docs")
    assert docs == []


def test_render_ascii_docs_read_only(tmp_path):
    path = tmp_path / "read-only"
    mkdir(path)
    chmod(path, 0o555)
    with pytest.raises(RenderingError, match="^Failed to render AsciiDoc for SampleModel: \[Errno 13\] Permission denied:"):
        render_ascii_docs(SAMPLE_MODEL_CONTEXT, path)