"""
Generate the Jinja2 context from the JSON schemas.
________________________________________________________________________________

Created by brightSPARK Labs
www.brightsparklabs.com
"""

# ------------------------------------------------------------------------------
# IMPORT
# ------------------------------------------------------------------------------

from typing import Any

# ------------------------------------------------------------------------------
# PUBLIC FUNCTIONS
# ------------------------------------------------------------------------------


def generate_jinja2_context(json_schemas: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Convert the json schemas to a jinja2 context.

    Args:
        json_schemas: JSON schemas of the pydantic models.

    Returns:
        The context for the jinja2 template.
    """

    contexts: dict[str, Any] = {}

    for model_name, json_schema in json_schemas.items():
        required = set(json_schema.get("required", []))
        fields: list[dict[str, Any]] = []

        for field_name, prop in json_schema.get("properties", {}).items():
            fields.append(
                {
                    "name": field_name,
                    "required": field_name in required,
                    "description": prop.get("description", ""),
                    "type": prop.get("type"), # Built-in python type (e.g. str).
                    "format": prop.get("format"), # Imported type (e.g. datetime). 
                    "$ref": prop.get("$ref"), # Reference to another pydantic model (e.g. #/$def/MyModel). Replaces type and format.
                    "anyOf": prop.get("anyOf"), # List of types when multiple types are allowed (e.g. str | None). Contains the type ,format and ref.
                    "item_dict": prop.get("items"), # Sub-types of collections (e.g. the str part of list[str]).
                    "minItems": prop.get("minItems"),
                    "constraints": prop.get("constraints"),
                    "examples": prop.get("examples"),
                }
            )

        contexts[model_name] = {
            "title": json_schema.get("title", model_name),
            "description": json_schema.get("description", ""),
            "fields": fields,
        }

    return contexts
