import os
import pytest
from unittest.mock import MagicMock
from pigal_flask.managers import ProjectManager


# ------------------------------------------------
#  ARCHITECTURE
# ------------------------------------------------


def test_extends_naming_mixin():
    # Given
    from pigal_flask.mixins import NamingMixin

    # When / Then
    assert issubclass(ProjectManager, NamingMixin)


# ------------------------------------------------
#  PROPERTIES
# ------------------------------------------------


@pytest.fixture
def manager():
    return ProjectManager()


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


def test_create_extra_context_builds_cookiecutter_context(manager):
    # Given
    directory = "any"
    name = "Some"
    version = "2.0"

    # Then
    extra_context = manager._create_extra_context(directory, version, name=name)

    # Then
    assert extra_context == {
        "project_dir": directory,
        "project_name": name,
        "project_version": version,
    }


def test_create_extra_context_generates_default_name(manager):
    # Given
    directory = "any_project"
    version = "2.0"

    # Then
    extra_context = manager._create_extra_context(directory, version)

    # Then
    assert extra_context["project_name"] == "AnyProject"


def test_create_project_dir_calls_cookiecutter(manager, cookiecutter):
    # Given
    root_dir = "C:/demos"
    extra_context = {"x": 1}
    template_path = os.path.join(manager.templates_dir, "cookiecutters/project")

    # When
    manager._create_project_dir(root_dir, extra_context)

    # Then
    cookiecutter.assert_called_with(
        template_path,
        no_input=True,
        output_dir=root_dir,
        extra_context=extra_context,
    )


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
    manager._create_extra_context = MagicMock()
    manager._create_module_dir = MagicMock()
    manager._create_project_dir = MagicMock()
    return manager


def test_create_project_creates_extra_context(manager_before_creation):
    # Given
    manager = manager_before_creation
    root_dir = "C:/demos"
    directory = "any"
    name = "Some"
    version = "2.0"

    # When
    manager.create_project(root_dir, directory, version, name=name)

    # Then
    manager._create_extra_context.assert_called_with(directory, version, name=name)


def test_create_project_creates_project_dir(manager_before_creation):
    # Given
    manager = manager_before_creation
    manager._create_extra_context.return_value = {"x": 0}
    root_dir = "C:/demos"
    directory = "any"
    name = "Some"
    version = "2.0"

    # When
    manager.create_project(root_dir, directory, version, name=name)

    # Then
    manager._create_project_dir.assert_called_with(root_dir, {"x": 0})


@pytest.mark.parametrize("module_name", ["auth", "home"])
def test_create_project_creates_module_dir(manager_before_creation, module_name):
    # Given
    manager = manager_before_creation
    manager._create_extra_context.return_value = {"x": 0}
    root_dir = "C:/demos"
    directory = "any"
    name = "Some"
    version = "2.0"
    modules_dir = os.path.join(root_dir, "any", "modules")
    template_name = f"cookiecutters/{module_name}"

    # When
    manager.create_project(root_dir, directory, version, name=name)

    # Then
    manager._create_module_dir.assert_any_call(modules_dir, template_name, {"x": 0})
