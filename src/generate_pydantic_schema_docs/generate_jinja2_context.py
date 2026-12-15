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

from generate_pydantic_schema_docs.exceptions import ContextGenerationError


# ------------------------------------------------------------------------------
# PUBLIC FUNCTIONS
# ------------------------------------------------------------------------------


def generate_jinja2_context(json_schemas: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Convert the JSON schemas to a jinja2 context.

    Args:
        json_schemas: JSON schemas of the pydantic models.

    Returns:
        The context for the jinja2 template.
    """

    contexts: dict[str, Any] = {}

    for model_name, json_schema in json_schemas.items():
        contexts[model_name] = _get_model(model_name, json_schema)

    return contexts


def _get_model(model_name: str, json_schema: dict[str, Any], defs: dict[str, dict[str, Any]] = {}):
    """Generates the jinja2 context for a model from JSON schema.

    Args:
        model_name: The pydantic model name.
        json_schema: The JSON schema representing a model.
        defs: The root level defs field, defaults to {}.

    Returns:
        The jinja2 context for the provided model.
    """
    if not isinstance(json_schema, dict):
        raise ContextGenerationError(
            f"JSON schema must be a dict, received type: {type(json_schema).__name__}"
        )

    new_defs: dict[str, dict[str, Any]] = json_schema.get("$defs", defs)
    # Models which have a field matching their own type will store their
    # properties in a $defs field. The def value is then referenced by a key
    # in the $ref field. Use recursion to extract any top level refs.
    if "title" not in json_schema and "$ref" in json_schema:
        ref_key: str = json_schema.get("$ref", "")
        ref: dict[str, Any] = new_defs.get(ref_key.replace("#/$defs/", ""), {})
        return _get_model(model_name, ref, new_defs)

    required = set(json_schema.get("required", []))
    fields: list[dict[str, Any]] = []
    for field_name, prop in json_schema.get("properties", {}).items():
        fields.append(
            {
                "name": field_name,
                "required": field_name in required,
                "description": prop.get("description"),
                # Built-in python type.
                "type": prop.get("type"),
                # Type formatting, such as `datetime`.
                **get_prop_if_exists("format", prop),
                # Literal type values.
                **get_prop_if_exists("const", prop),
                # Reference to models or enums, stored in `$defs` field (e.g.'#/$defs/MyModel).
                **get_prop_if_exists("$ref", prop),
                # List of union type values, `oneOf` is used when discriminators are present.
                **get_prop_if_exists("anyOf", prop),
                **get_prop_if_exists("oneOf", prop),
                # Array element types.
                # `items` for lists, `prefixItems` for tuples, `additionalProperties` for dicts
                **get_prop_if_exists("items", prop),
                **get_prop_if_exists("prefixItems", prop),
                **get_prop_if_exists("additionalProperties", prop),
                **get_prop_if_exists("examples", prop),
                **get_prop_if_exists("default", prop),
                **get_prop_if_exists("deprecated", prop),
                # Various field level constraints.
                **get_constraints(prop),
            }
        )

    return {
        "title": json_schema.get("title", model_name),
        "description": json_schema.get("description", ""),
        "fields": fields,
        "defs": new_defs,
    }


def get_prop_if_exists(key: str, properties: dict[str, Any]):
    """Gets the property value from a dict, only if the property key exists.

    Args:
        key: The property key.
        properties: The dict of properties to retrieve values from.

    Returns:
        The property key value pairing, or {} if property isn't present.
    """
    return {key: properties.get(key)} if key in properties else {}


def get_constraints(properties: dict[str, Any]):
    """Gets the contraints properties for a field.

    Args:
        properties: The dict of properties for a field to retrieve constraints from.

    Returns:
        A dict of constraints under the 'constraints' key, or {} if no constraints are found.
    """
    min_length = properties.get("minItems") or properties.get("minLength")
    max_length = properties.get("maxItems") or properties.get("maxLength")
    constraints = {
        **({"Minimum length": min_length} if min_length else {}),
        **({"Maximum length": max_length} if max_length else {}),
        **(
            {"Maximum decimal places": properties.get("decimal_places")}
            if "decimal_places" in properties
            else {}
        ),
        **({"Maximum digits": properties.get("max_digits")} if "max_digits" in properties else {}),
        **(
            {"Must be a multiple of": properties.get("multiple_of")}
            if "multiple_of" in properties
            else {}
        ),
    }
    return {"constraints": constraints} if constraints != {} else {}
