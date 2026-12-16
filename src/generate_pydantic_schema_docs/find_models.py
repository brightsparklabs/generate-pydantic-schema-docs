"""
Discovery of pydantic models.
________________________________________________________________________________

Created by brightSPARK Labs
www.brightsparklabs.com
"""

# ------------------------------------------------------------------------------
# IMPORTS
# ------------------------------------------------------------------------------

import importlib
import inspect
from pathlib import Path
import sys
import tomllib
from types import ModuleType
from typing import Any

from pydantic import BaseModel

from generate_pydantic_schema_docs.exceptions import ModelDiscoveryError

# ------------------------------------------------------------------------------
# PUBLIC FUNCTIONS
# ------------------------------------------------------------------------------


def _import_package(module_path: Path) -> ModuleType:
    """Imports the root python module from the module path.

    Args:
        module_path: The module path.

    Returns:
        The root python module.
    """
    sys.path.insert(0, str(module_path.parent.absolute()))
    try:
        return importlib.import_module(module_path.name)
    finally:
        sys.path.insert(0, str(module_path.parent.absolute()))


def _filter_module(file_path: Path, module_path: Path):
    """Compares the given python module path with configured filters.

    Args:
        file_path (Path): File path of the python module to filter.
        module_path (Path): Path of the root project containing the pyproject config file.

    Returns:
        True if the module passes filtering. False if the module should be filtered out.
    """
    config: dict[str, Any] = {}
    try:
        with open(module_path.parent / "pyproject.toml", "rb") as config_file:
            tools: dict[str, Any] = tomllib.load(config_file).get("tool", {})
            config = tools.get("generate-pydantic-schema-docs", {})
    except FileNotFoundError:
        pass

    inclusions: list[str] = config.get("inclusions", [])
    exclusions: list[str] = config.get("exclusions", ["test"])

    if len(inclusions) > 0 and not any(
        substring.lower() in str(file_path).lower() for substring in inclusions
    ):
        return False

    if any(substring.lower() in str(file_path).lower() for substring in exclusions):
        return False

    return True


def _discover_modules(module_path: Path) -> list[ModuleType]:
    """Discovers the python modules from a module path.

    Args:
        module_path: The path directory where the python module is located.

    Raises:
        ModelDiscoveryError: Raised when the module could not be imported.
        RuntimeError: If there were any modules which could not be correctly imported.

    Returns:
        The modules which were imported.
    """
    module_name: str = module_path.name
    # Try to import the module.
    try:
        module: ModuleType = _import_package(module_path)
    except ImportError as e:
        raise ModelDiscoveryError(f"Could not import module '{module_name}': {e}") from e

    modules: list[ModuleType] = [module]

    module_import_errors: list[str] = []

    # Discover submodules if this is a package.
    for file_path in module_path.rglob("*.py"):
        relative_path: Path = file_path.relative_to(module_path)

        if not _filter_module(relative_path, module_path):
            continue

        parts: tuple[str, ...] = relative_path.with_suffix("").parts

        if parts[-1] == "__init__":
            parts = parts[:-1]

        if len(parts) == 0 or parts is None:
            continue

        submodule_name: str = f"{module_name}.{'.'.join(parts)}"

        try:
            submodule = importlib.import_module(submodule_name)
            modules.append(submodule)
        except ImportError:
            module_import_errors.append(submodule_name)

    if module_import_errors:
        raise RuntimeError(f"Could not import the following submodules: {module_import_errors}")

    return modules


def _discover_models(modules: list[ModuleType]) -> list[type[BaseModel]]:
    """Find all the pydantic models in a list of python modules.

    Args:
        modules: The python modules found.

    Raises:
        ModelDiscoveryError: Raise if no pydantic models were found.

    Returns:
        The list of pydantic models found.
    """
    models: list[type[BaseModel]] = []
    # Find all the pydantic models.
    for current_module in modules:
        for _, obj in inspect.getmembers(current_module, inspect.isclass):
            if (
                issubclass(obj, BaseModel)
                and obj is not BaseModel
                and obj.__module__ == current_module.__name__
            ):
                models.append(obj)

    # If no models were found, throw and error.
    if len(models) == 0:
        raise ModelDiscoveryError("No Pydantic models found.")

    # Sort models.
    return sorted(models, key=lambda model: model.__name__)


def find_models(
    module_path: Path,
) -> list[type[BaseModel]]:
    """Discover Pydantic models defined in a Python module.

    Args:
        module_path: The path containing the python module.

    Returns:
        The list of pydantic models found.
    """

    modules: list[ModuleType] = _discover_modules(module_path)

    return _discover_models(modules)
