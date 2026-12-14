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
from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict
import pytest

from generate_pydantic_schema_docs.exceptions import SchemaGenerationError
from generate_pydantic_schema_docs.generate_json_schema import (
    generate_json_schema,
)


# ------------------------------------------------------------------------------
# SETUP
# ------------------------------------------------------------------------------


class SampleModel(BaseModel):
    """Sample model description."""
    model_config = ConfigDict(use_attribute_docstrings=True)
    name: str = Field(..., examples=["name1", "name2"])
    desc: str | None = None
    """desc field docstring"""
    array: list[datetime | list[int]] = Field(min_length=3,
                                              description="list type field")


class SelfReferenceModel(BaseModel):
    name: str
    reference: SelfReferenceModel


# ------------------------------------------------------------------------------
# TESTS
# ------------------------------------------------------------------------------


def test_generate_json_schema():
    json = generate_json_schema([SampleModel])
    assert json == {
        'SampleModel': {
            'description': 'Sample model description.',
            'properties': {
                'name': {
                    'examples': ['name1', 'name2'],
                    'title': 'Name',
                    'type': 'string',
                },
                'desc': {
                    'anyOf': [
                        {'type': 'string'},
                        {'type': 'null'}
                    ],
                    'default': None,
                    'description': 'desc field docstring',
                    'title': 'Desc',
                },
                'array': {
                    'description': 'list type field',
                    'items': {
                        'anyOf': [
                            {
                                'format': 'date-time',
                                'type': 'string'
                            },
                            {
                                'items': {
                                    'type': 'integer'
                                },
                                'type': 'array'
                            }
                        ]
                    },
                    'minItems': 3,
                    'title': 'Array',
                    'type': 'array',
                }
            },
            'required': ['name', 'array'],
            'title': 'SampleModel',
            'type': 'object',
        },
    }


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
    assert json["SelfReferenceModel"] == {
        '$defs': {
            'SelfReferenceModel': {
                'properties': {
                    'name': {
                        'title': 'Name',
                        'type': 'string',
                    },
                    'reference': {
                        '$ref': '#/$defs/SelfReferenceModel',
                    },
                },
                'required': [
                    'name',
                    'reference',
                ],
                'title': 'SelfReferenceModel',
                'type': 'object',
            },
        },
        '$ref': '#/$defs/SelfReferenceModel',
    }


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
