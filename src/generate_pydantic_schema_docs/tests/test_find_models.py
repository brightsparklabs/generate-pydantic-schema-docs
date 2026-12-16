"""
Tests for find_models methods and helpers.
________________________________________________________________________________

Created by brightSPARK Labs
www.brightsparklabs.com
"""


# ------------------------------------------------------------------------------
# IMPORTS
# ------------------------------------------------------------------------------

import importlib
import re
from pathlib import Path
from types import ModuleType

import pytest
from pydantic import BaseModel

from generate_pydantic_schema_docs.exceptions import ModelDiscoveryError
from generate_pydantic_schema_docs.find_models import (
    _discover_modules,
    find_models,
    _discover_models,
    _filter_module,
)


# ------------------------------------------------------------------------------
# SETUP
# ------------------------------------------------------------------------------


@pytest.fixture()
def sample_modules(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root: Path = tmp_path / "sample_package"
    root.mkdir()
    (root / "__init__.py").write_text("# sample init file")
    (root / "sample_a.py").write_text("def exec():\n    return True")

    sub_package = root / "sub_package"
    sub_package.mkdir()
    (sub_package / "__init__.py").write_text("# sub init file")
    (sub_package / "sample_model.py").write_text("""
from pydantic import BaseModel
    
class SampleModel(BaseModel):
    \"\"\"Sample Model Description\"\"\"
    name: str
    \"\"\"Name field description\"\"\"
    description: str | None = None
""")
    (sub_package / "sample_b.py").write_text("def exec():\n    return 'b'")

    monkeypatch.syspath_prepend(str(root.parent.absolute()))

    return root


# ------------------------------------------------------------------------------
# TESTS
# ------------------------------------------------------------------------------


def test_discover_modules(sample_modules):
    modules = _discover_modules(sample_modules)
    module_names = [module.__name__ for module in modules]
    expected_names = [
        "sample_package",
        "sample_package.sample_a",
        "sample_package.sub_package",
        "sample_package.sub_package.sample_model",
        "sample_package.sub_package.sample_b",
    ]
    assert sorted(module_names) == sorted(expected_names)


def test_discover_modules_invalid_package(sample_modules):
    with pytest.raises(
        ModelDiscoveryError,
        match="Could not import module 'invalid_package': No module named 'invalid_package'",
    ):
        _discover_modules(sample_modules.parent / "invalid_package")


def test_discover_modules_invalid_module(sample_modules, monkeypatch):
    import_method = importlib.import_module

    def mock_import(name, package=None):
        if name == "sample_package.sample_a":
            raise ImportError(f"Mock error ({name})")
        return import_method(name, package)

    monkeypatch.setattr(importlib, "import_module", mock_import)

    with pytest.raises(
        RuntimeError,
        match=re.escape("Could not import the following submodules: ['sample_package.sample_a']"),
    ):
        _discover_modules(sample_modules)


def test_discover_models(monkeypatch):
    module = ModuleType("sample_pydantic_module")
    sample_model = type(
        "SampleModel",
        (BaseModel,),
        {
            "__module__": module.__name__,
            "__annotations__": {"name": str, "desc": str | None},
            "desc": None,
        },
    )
    sample_model.__module__ = module.__name__
    monkeypatch.setattr(module, sample_model.__name__, sample_model, raising=False)

    models = _discover_models([module])
    assert models == [sample_model]


@pytest.mark.parametrize("modules", [[], [ModuleType("mod_name", "module desc.")]])
def test_discover_models_no_models(modules: list[ModuleType]):
    with pytest.raises(ModelDiscoveryError, match="No Pydantic models found."):
        _discover_models(modules)


def test_filter_modules_default(tmp_path):
    valid_path: Path = Path("valid/path.py")
    invalid_path: Path = Path("invalid/test/path.py")
    module_path: Path = tmp_path / "module"
    assert _filter_module(valid_path, module_path)
    assert not _filter_module(invalid_path, module_path)


def test_filter_modules_custom(tmp_path):
    include_path: Path = Path("include/test/path.py")
    exclude_path: Path = Path("exclude/path.py")
    both_path: Path = Path("include/exclude/path.py")
    module_path: Path = tmp_path / "module"
    (tmp_path / "pyproject.toml").write_text("""
        [tool.generate-pydantic-schema-docs]
        inclusions = ['include']
        exclusions = ['exclude']
    """)
    assert _filter_module(include_path, module_path)
    assert not _filter_module(exclude_path, module_path)
    assert not _filter_module(both_path, module_path)


def test_find_models(sample_modules):
    models = find_models(sample_modules)
    data = [
        {"name": model.__name__, "fields": [name for name in model.model_fields.keys()]}
        for model in models
    ]
    assert data == [{"name": "SampleModel", "fields": ["name", "description"]}]
