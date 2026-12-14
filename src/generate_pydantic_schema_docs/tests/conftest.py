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
                'minItems': 3
            },
        ],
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
    }
}
"""Expected jinja2 context generation from the SelfReferenceModel JSON."""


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