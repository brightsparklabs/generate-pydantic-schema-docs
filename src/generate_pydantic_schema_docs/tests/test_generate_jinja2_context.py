"""
Tests for generate_jinja2_context method.
________________________________________________________________________________

Created by brightSPARK Labs
www.brightsparklabs.com
"""


# ------------------------------------------------------------------------------
# IMPORTS
# ------------------------------------------------------------------------------

import pytest

from generate_pydantic_schema_docs.exceptions import ContextGenerationError
from generate_pydantic_schema_docs.generate_jinja2_context import (
    generate_jinja2_context,
)
from generate_pydantic_schema_docs.tests.conftest import (
    SAMPLE_MODEL_JSON,
    SAMPLE_MODEL_CONTEXT,
    SELF_REFERENCE_MODEL_JSON,
    SELF_REFERENCE_MODEL_CONTEXT,
    ALL_TYPE_MODEL_JSON,
    ALL_TYPE_MODEL_CONTEXT,
)


# ------------------------------------------------------------------------------
# TESTS
# ------------------------------------------------------------------------------


def test_generate_jinja2_context():
    context = generate_jinja2_context(SAMPLE_MODEL_JSON)
    assert context == SAMPLE_MODEL_CONTEXT


def test_generate_jinja2_context_ref_extraction():
    context = generate_jinja2_context(SELF_REFERENCE_MODEL_JSON)
    assert context == SELF_REFERENCE_MODEL_CONTEXT


def test_generate_jinja2_context_all_types():
    context = generate_jinja2_context(ALL_TYPE_MODEL_JSON)
    assert context == ALL_TYPE_MODEL_CONTEXT


def test_generate_jinja2_context_discriminator():
    partial_discriminator_json = {
        "DiscModel": {
            "properties": {
                "discriminated": {
                    "discriminator": {
                        "mapping": {"1": "#/$defs/Model1", "2": "#/$defs/Model2"},
                        "propertyName": "disc",
                    },
                    "oneOf": [{"$ref": "#/$defs/Model1"}, {"$ref": "#/$defs/Model2"}],
                    "title": "Discriminated",
                }
            }
        }
    }
    context = generate_jinja2_context(partial_discriminator_json)
    assert context["DiscModel"] == {
        "title": "DiscModel",
        "description": "",
        "fields": [
            {
                "name": "discriminated",
                "required": False,
                "description": None,
                "type": None,
                "oneOf": [
                    {"$ref": "#/$defs/Model1"},
                    {"$ref": "#/$defs/Model2"},
                ],
            },
        ],
        "defs": {},
    }


def test_generate_jinja2_context_empty():
    context = generate_jinja2_context({})
    assert context == {}


def test_generate_jinja2_context_malformed():
    json = {"description": "invalid description", "model": {}}
    with pytest.raises(
        ContextGenerationError, match="JSON schema must be a dict, received type: str"
    ):
        generate_jinja2_context(json)
