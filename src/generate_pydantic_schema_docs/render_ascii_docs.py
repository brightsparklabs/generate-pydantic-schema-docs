"""
Renders ASCII docs from jinja2 context.
________________________________________________________________________________

Created by brightSPARK Labs
www.brightsparklabs.com
"""

# ------------------------------------------------------------------------------
# IMPORTS
# ------------------------------------------------------------------------------

from pathlib import Path
from typing import Any
from jinja2 import Environment, FileSystemLoader, Template

from generate_pydantic_schema_docs.exceptions import RenderingError


# ------------------------------------------------------------------------------
# PUBLIC FUNCTION
# ------------------------------------------------------------------------------


def render_ascii_docs(jinja2_context: dict[str, dict[str, Any]], output: Path) -> list[Path]:
    """Generate individual AsciiDoc files and an index for a module.

    Args:
        jinja2_context: The jinja2 context.
        output: Destination path to write AsciiDoc files to.

    Returns:
        The paths of each generated file.
    """

    template_dir = Path(__file__).parent / "templates"

    environment = Environment(
        loader=FileSystemLoader(template_dir),
        trim_blocks=True,
        lstrip_blocks=True,
        autoescape=False,
    )

    generated_files: list[Path] = []

    # Generate individual model documentation.
    for model_name, model_context in jinja2_context.items():
        template: Template = environment.get_template("schema.adoc.j2")
        output.mkdir(parents=True, exist_ok=True)
        output_path = output / f"{model_name.lower()}.adoc"
        try:
            output_path.write_text(
                template.render(**model_context),
                encoding="utf-8",
            )
        except Exception as e:
            raise RenderingError(f"Failed to render AsciiDoc for {model_name}: {e}") from e

        generated_files.append(output_path)

    return generated_files
