"""
Tests for generate_json_schema method.
________________________________________________________________________________

Created by brightSPARK Labs
www.brightsparklabs.com
"""


# ------------------------------------------------------------------------------
# IMPORTS
# ------------------------------------------------------------------------------


from typing import Callable, Literal

from pydantic import BaseModel, Field
import pytest

from generate_pydantic_schema_docs.exceptions import SchemaGenerationError
from generate_pydantic_schema_docs.generate_json_schema import (
    generate_json_schema,
)
from generate_pydantic_schema_docs.tests.conftest import (
    SAMPLE_MODEL_JSON,
    SampleModel,
    SelfReferenceModel,
    SELF_REFERENCE_MODEL_JSON,
    AllTypeModel,
    ALL_TYPE_MODEL_JSON,
)

# ------------------------------------------------------------------------------
# TESTS
# ------------------------------------------------------------------------------


def test_generate_json_schema():
    json = generate_json_schema([SampleModel])
    assert json == SAMPLE_MODEL_JSON


def test_generate_json_schema_discriminator():
    model1 = type("Model1", (BaseModel,),
                  {"__annotations__": {'disc': Literal["1"]}})
    model2 = type("Model2", (BaseModel,),
                  {"__annotations__": {'disc': Literal["2"]}})
    discriminator_model = type("DiscModel", (BaseModel,), {
        "__annotations__": {'discriminated': model1 | model2},
        "discriminated": Field(..., discriminator="disc")
    })
    assert issubclass(discriminator_model, BaseModel)
    json = generate_json_schema([discriminator_model])
    assert json['DiscModel']['properties']['discriminated'] == {
        'discriminator': {
            'mapping': {'1': '#/$defs/Model1', '2': '#/$defs/Model2'},
            'propertyName': 'disc',
        },
        'oneOf': [{'$ref': '#/$defs/Model1'}, {'$ref': '#/$defs/Model2'}],
        'title': 'Discriminated',
    }


def test_generate_json_schema_self_reference():
    json = generate_json_schema([SelfReferenceModel])
    assert json == SELF_REFERENCE_MODEL_JSON


def test_generate_json_schema_all_types():
    json = generate_json_schema([AllTypeModel])
    assert json == ALL_TYPE_MODEL_JSON


def test_generate_json_schema_empty():
    for models in [[], None]:
        json = generate_json_schema(models)
        assert json == {}


def test_generate_json_schema_throw():
    invalid_json_model: type = type("SampleModel", (BaseModel,), {
        "__annotations__": {"invalid": Callable}
    })
    assert issubclass(invalid_json_model, BaseModel)
    with pytest.raises(SchemaGenerationError,
                       match="^Could not generate JSON Schemas: "):
        generate_json_schema([invalid_json_model])
