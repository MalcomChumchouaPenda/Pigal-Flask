import os
import pytest
from unittest.mock import MagicMock
from pigal_flask.managers import DomainManager
from pigal_flask.exceptions import InvalidCommandContext


# ------------------------------------------------
#  ARCHITECTURE
# ------------------------------------------------


def test_extends_naming_mixin():
    # Given
    from pigal_flask.mixins import NamingMixin

    # When / Then
    assert issubclass(DomainManager, NamingMixin)


# ------------------------------------------------
#  PROPERTIES
# ------------------------------------------------


@pytest.fixture
def manager():
    return DomainManager()


def test_has_default_templates_dir(manager):
    # Given
    from pigal_flask import managers

    expected = os.path.dirname(managers.__file__)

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


def test_check_root_dir_doesnt_raise_error_if_domains_exists(manager, tmp_path):
    # Given
    root_dir = tmp_path / "demo"
    domains_dir = root_dir / "domains"
    domains_dir.mkdir(parents=True)

    # When / Then
    manager._check_root_dir(root_dir)


def test_check_root_dir_raise_error_if_domains_not_exists(manager, tmp_path):
    # Given
    root_dir = tmp_path / "demo"
    root_dir.mkdir(parents=True)

    # When / Then
    match_ = "create-domain must be executed from project dir"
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


def test_create_domain_dir_calls_cookiecutter(manager, cookiecutter):
    # Given
    domains_dir = "C:/demos"
    template_name = "any"
    extra_context = {"x": 1}
    template_path = os.path.join(manager.templates_dir, "any")

    # When
    manager._create_domain_dir(domains_dir, template_name, extra_context)

    # Then
    cookiecutter.assert_called_with(
        template_path,
        no_input=True,
        overwrite_if_exists=True,
        skip_if_file_exists=False,
        output_dir=domains_dir,
        extra_context=extra_context,
    )


@pytest.fixture
def manager_before_creation(manager):
    # Given
    manager._check_root_dir = MagicMock()
    manager._create_extra_context = MagicMock()
    manager._create_domain_dir = MagicMock()
    return manager


def test_create_project_checks_root_dir(manager_before_creation):
    # Given
    manager = manager_before_creation
    root_dir = "C:/demos"
    directory = "any"
    name = "Some"

    # When
    manager.create_domain(root_dir, directory, name=name)

    # Then
    manager._check_root_dir.assert_called_with(root_dir)


def test_create_project_creates_extra_context(manager_before_creation):
    # Given
    manager = manager_before_creation
    root_dir = "C:/demos"
    directory = "any"
    name = "Some"

    # When
    manager.create_domain(root_dir, directory, name=name)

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
    domains_dir = os.path.join(root_dir, "domains")

    # When
    manager.create_domain(root_dir, directory, name=name, template=template)

    # Then
    manager._create_domain_dir.assert_any_call(domains_dir, expected, {"x": 0})
