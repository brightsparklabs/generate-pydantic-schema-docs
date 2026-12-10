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
         contexts[model_name] = _get_model(model_name, json_schema)

    return contexts

def _get_model(model_name: str, json_schema: dict[str, Any]):
        # Models which have a field matching their own type will store their properties in a $defs field.
        # This field is then referenced in the $ref field. Use recursive logic to extract any top level refs.
        if('title' not in json_schema and '$ref' in json_schema):
            defs: dict[str, dict[str, Any]] = json_schema.get("$defs", {})
            ref_key: str = json_schema.get('$ref', "")
            ref: dict[str, Any] = defs.get(ref_key.replace("#/$defs/", ""), {})
            return _get_model(model_name, ref)
        
        required = set(json_schema.get("required", []))
        fields: list[dict[str, Any]] = []
        for field_name, prop in json_schema.get("properties", {}).items():
            fields.append(
                {
                    "name": field_name,
                    "required": field_name in required,
                    "description": prop.get("description"),
                    "type": prop.get("type"), # Built-in python type (e.g. str).
                    "format": prop.get("format"), # Imported type (e.g. datetime).
                    "const": prop.get("const"), # String literal value(s).
                    "$ref": prop.get("$ref"), # Reference to another pydantic model (e.g. #/$def/MyModel). Replaces type and format.
                    "anyOf": prop.get("anyOf"), # List of union types (e.g. str | None). Can contains type, format, const, default, $ref.
                    "oneOf": prop.get("oneOf"), # List of union types with discriminators.
                    "item_dict": prop.get("items"), # Sub-types of collections (e.g. the str part of list[str]).
                    "minItems": prop.get("minItems"),
                    "constraints": prop.get("constraints"),
                    "examples": prop.get("examples"),
                    # Valid None values need the key excluded from the returned dict.
                    **({"default": prop.get("default")} if "default" in prop else {}), # Default field value. 
                }
            )

        return {
            "title": json_schema.get("title", model_name),
            "description": json_schema.get("description", ""),
            "fields": fields,
        }

