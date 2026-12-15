"""
Global pytest conftest module.
________________________________________________________________________________

Created by brightSPARK Labs
www.brightsparklabs.com
"""

# ------------------------------------------------------------------------------
# IMPORTS
# ------------------------------------------------------------------------------


from datetime import datetime
from enum import Enum
from ipaddress import IPv4Address
from pathlib import Path
from typing import Literal, Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

# ------------------------------------------------------------------------------
# CONSTANTS
# ------------------------------------------------------------------------------


SAMPLE_MODEL_JSON = {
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
"""JSON representation of the SampleModel."""

SELF_REFERENCE_MODEL_JSON = {
    'SelfReferenceModel': {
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
}
"""JSON representation of the SelfReferenceModel."""

ALL_TYPE_MODEL_JSON = {
    'AllTypeModel': {
        '$defs': {
            'EnumType': {
                'enum': ['one','two'],
                'title': 'EnumType',
                'type': 'string',
            },
            **SAMPLE_MODEL_JSON,
        },
        'properties': {
            'basic': {
                'anyOf': [
                    {'type': 'string'},
                    {'type': 'integer'},
                    {
                        'items': {'type': 'string'},
                        'type': 'array',
                    },
                    {
                        'additionalProperties': {
                            'maxItems': 2,
                            'minItems': 2,
                            'prefixItems': [
                                {'type': 'string'},
                                {},
                            ],
                            'type': 'array',
                        },
                        'type': 'object',
                    },
                    {
                        'items': {'type': 'string'},
                        'type': 'array',
                        'uniqueItems': True,
                    },
                    {'type': 'boolean'},
                    {
                        'format': 'binary',
                        'type': 'string',
                    },
                    {'type': 'null'},
                ],
                'title': 'Basic',
            },
            'other': {
                'anyOf': [
                    {'format': 'ipv4', 'type': 'string'},
                    {'format': 'uuid', 'type': 'string'},
                    {'const': 'literal', 'type': 'string'},
                    {'format': 'path', 'type': 'string'},
                ],
                'title': 'Other',
            },
            'reference': {
                'anyOf': [
                    {'$ref': '#/$defs/EnumType'},
                    {'$ref': '#/$defs/SampleModel'},
                ],
                'title': 'Reference',
            },
            'validation_alias': {
                'anyOf': [
                    {'type': 'string'},
                    {'type': 'integer'},
                ],
                'decimal_places': 97,
                'deprecated': True,
                'maxLength': 98,
                'max_digits': 99,
                'multiple_of': 2,
                'title': 'Validation Alias',
            },
        },
        'required': [
            'basic',
            'other',
            'reference',
            'validation_alias',
        ],
        'title': 'AllTypeModel',
        'type': 'object',
    },
}
"""JSON representation of the AllTypeModel."""

SAMPLE_MODEL_CONTEXT = {
    'SampleModel': {
        'title': 'SampleModel',
        'description': 'Sample model description.',
        'fields': [
            {
                'name': 'name',
                'required': True,
                'description': None,
                'type': 'string',
                'examples': [
                    'name1',
                    'name2',
                ],
            },
            {
                'name': 'desc',
                'required': False,
                'description': 'desc field docstring',
                'type': None,
                'anyOf': [
                    {
                        'type': 'string',
                    },
                    {
                        'type': 'null',
                    },
                ],
                'default': None,
            },
            {
                'name': 'array',
                'required': True,
                'description': 'list type field',
                'type': 'array',
                'items': {
                    'anyOf': [
                        {
                            'format': 'date-time',
                            'type': 'string',
                        },
                        {
                            'items': {
                                'type': 'integer',
                            },
                            'type': 'array',
                        },
                    ],
                },
                'constraints': {
                    'Minimum length': 3,
                }
            },
        ],
        'defs': {},
    },
}
"""Expected jinja2 context generation from the SampleModel JSON."""


SELF_REFERENCE_MODEL_CONTEXT = {
    'SelfReferenceModel': {
        'title': 'SelfReferenceModel',
        'description': '',
        'fields': [
            {
                'name': 'name',
                'required': True,
                'description': None,
                'type': 'string',
            },
            {
                'name': 'reference',
                'required': True,
                'description': None,
                'type': None,
                '$ref': '#/$defs/SelfReferenceModel',
            },
        ],
        'defs': {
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
    },
}
"""Expected jinja2 context generation from the SelfReferenceModel JSON."""


ALL_TYPE_MODEL_CONTEXT = {
    'AllTypeModel': {
        'title': 'AllTypeModel',
        'description': '',
        'fields': [
            {
                'name': 'basic',
                'required': True,
                'description': None,
                'type': None,
                'anyOf': [
                    {
                        'type': 'string',
                    },
                    {
                        'type': 'integer',
                    },
                    {
                        'items': {
                            'type': 'string',
                        },
                        'type': 'array',
                    },
                    {
                        'additionalProperties': {
                            'maxItems': 2,
                            'minItems': 2,
                            'prefixItems': [
                                {
                                    'type': 'string',
                                },
                                {},
                            ],
                            'type': 'array',
                        },
                        'type': 'object',
                    },
                    {
                        'items': {
                            'type': 'string',
                        },
                        'type': 'array',
                        'uniqueItems': True,
                    },
                    {
                        'type': 'boolean',
                    },
                    {
                        'format': 'binary',
                        'type': 'string',
                    },
                    {
                        'type': 'null',
                    },
                ],
            },
            {
                'name': 'other',
                'required': True,
                'description': None,
                'type': None,
                'anyOf': [
                    {
                        'format': 'ipv4',
                        'type': 'string',
                    },
                    {
                        'format': 'uuid',
                        'type': 'string',
                    },
                    {
                        'const': 'literal',
                        'type': 'string',
                    },
                    {
                        'format': 'path',
                        'type': 'string',
                    },
                ],
            },
            {
                'name': 'reference',
                'required': True,
                'description': None,
                'type': None,
                'anyOf': [
                    {
                        '$ref': '#/$defs/EnumType',
                    },
                    {
                        '$ref': '#/$defs/SampleModel',
                    },
                ],
            },
            {
                'name': 'validation_alias',
                'required': True,
                'description': None,
                'type': None,
                'anyOf': [
                    {
                        'type': 'string',
                    },
                    {
                        'type': 'integer',
                    },
                ],
                'deprecated': True,
                'constraints': {
                    'Maximum length': 98,
                    'Maximum decimal places': 97,
                    'Maximum digits': 99,
                    'Must be a multiple of': 2,
                }
            },
        ],
        'defs': {
            'EnumType': {
                'enum': [
                    'one',
                    'two',
                ],
                'title': 'EnumType',
                'type': 'string',
            },
            **SAMPLE_MODEL_JSON,
        },
    },
}
"""Expected jinja2 context generation from the AllTypeModel JSON."""


# ------------------------------------------------------------------------------
# PUBLIC CLASSES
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


class EnumType(Enum):
    one = 'one'
    two = 'two'


class AllTypeModel(BaseModel):
    basic: str | int | list[str] | dict[str, tuple[complex, Any]] | set[str] | bool | bytes | None
    other: IPv4Address | UUID | type | Literal["literal"] | Path
    reference: EnumType | SampleModel
    fields: str | int = Field(
        ...,
        alias="alias",
        validation_alias="validation_alias",
        serialization_alias="serialization_alias",
        deprecated=True,
        frozen=True,
        multiple_of=2,
        max_digits=99,
        decimal_places=97,
        max_length=98,
    )