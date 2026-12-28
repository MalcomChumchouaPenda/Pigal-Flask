import os
import pytest
from unittest.mock import MagicMock
from pigal_flask.managers import ModuleManager
from pigal_flask.exceptions import InvalidCommandContext


# ------------------------------------------------
#  ARCHITECTURE
# ------------------------------------------------


def test_extends_naming_mixin():
    # Given
    from pigal_flask.mixins import NamingMixin

    # When / Then
    assert issubclass(ModuleManager, NamingMixin)


# ------------------------------------------------
#  PROPERTIES
# ------------------------------------------------


@pytest.fixture
def manager():
    return ModuleManager()


def test_has_default_templates_dir(manager):
    # Given
    from pigal_flask import components

    expected = os.path.dirname(components.__file__)

    # When / Then
    assert manager.templates_dir == expected


# ------------------------------------------------
#  BEHAVIORS
# ------------------------------------------------


@pytest.fixture
def cookiecutter(monkeypatch):
    # Given
    mock_cookiecutter = MagicMock()
    monkeypatch.setattr("pigal_flask.managers.cookiecutter", mock_cookiecutter)
    return mock_cookiecutter


def test_check_root_dir_doesnt_raise_error_if_modules_exists(manager, tmp_path):
    # Given
    root_dir = tmp_path / "demo"
    modules_dir = root_dir / "modules"
    modules_dir.mkdir(parents=True)

    # When / Then
    manager._check_root_dir(root_dir)


def test_check_root_dir_raise_error_if_modules_not_exists(manager, tmp_path):
    # Given
    root_dir = tmp_path / "demo"
    root_dir.mkdir(parents=True)

    # When / Then
    match_ = "create-module must be executed from project dir"
    with pytest.raises(InvalidCommandContext, match=match_):
        manager._check_root_dir(root_dir)


def test_create_extra_context_builds_cookiecutter_context(manager):
    # Given
    root_dir = "C:/demos"
    directory = "any"
    name = "Some"

    # Then
    extra_context = manager._create_extra_context(root_dir, directory, name=name)

    # Then
    assert extra_context == {
        "module_dir": directory,
        "module_name": name,
        "project_name": "demos",
    }


def test_create_extra_context_generates_default_name(manager):
    # Given
    root_dir = "C:/demos"
    directory = "any_project"

    # Then
    extra_context = manager._create_extra_context(root_dir, directory)

    # Then
    assert extra_context["module_name"] == "AnyProject"


def test_create_module_dir_calls_cookiecutter(manager, cookiecutter):
    # Given
    modules_dir = "C:/demos"
    template_name = "any"
    extra_context = {"x": 1}
    template_path = os.path.join(manager.templates_dir, "any")

    # When
    manager._create_module_dir(modules_dir, template_name, extra_context)

    # Then
    cookiecutter.assert_called_with(
        template_path,
        no_input=True,
        overwrite_if_exists=True,
        skip_if_file_exists=False,
        output_dir=modules_dir,
        extra_context=extra_context,
    )


@pytest.fixture
def manager_before_creation(manager):
    # Given
    manager._check_root_dir = MagicMock()
    manager._create_extra_context = MagicMock()
    manager._create_module_dir = MagicMock()
    return manager


def test_create_project_checks_root_dir(manager_before_creation):
    # Given
    manager = manager_before_creation
    root_dir = "C:/demos"
    directory = "any"
    name = "Some"

    # When
    manager.create_module(root_dir, directory, name=name)

    # Then
    manager._check_root_dir.assert_called_with(root_dir)


def test_create_project_creates_extra_context(manager_before_creation):
    # Given
    manager = manager_before_creation
    root_dir = "C:/demos"
    directory = "any"
    name = "Some"

    # When
    manager.create_module(root_dir, directory, name=name)

    # Then
    manager._create_extra_context.assert_called_with(root_dir, directory, name=name)


@pytest.mark.parametrize(
    "template, expected",
    [
        ("basic", "cookiecutters/ui"),
        ("standard", "cookiecutters/db"),
        ("api", "cookiecutters/api"),
        ("full", "cookiecutters/ui"),
        ("full", "cookiecutters/db"),
        ("full", "cookiecutters/api"),
    ],
)
def test_create_project_creates_module_dir(manager_before_creation, template, expected):
    # Given
    manager = manager_before_creation
    manager._create_extra_context.return_value = {"x": 0}
    root_dir = "C:/demos"
    directory = "any"
    name = "Some"
    modules_dir = os.path.join(root_dir, "modules")

    # When
    manager.create_module(root_dir, directory, name=name, template=template)

    # Then
    manager._create_module_dir.assert_any_call(modules_dir, expected, {"x": 0})
