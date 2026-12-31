import os
import pytest
from unittest.mock import MagicMock
from pigal_flask.managers import DomainManager
from pigal_flask.exceptions import InvalidCommandContext


# ------------------------------------------------
#  HIERARCHY
# ------------------------------------------------


def test_extends_naming_mixin():
    # Given
    from pigal_flask.mixins import NamingMixin

    # When / Then
    assert issubclass(DomainManager, NamingMixin)


def test_extends_cookiecutter_mixin():
    # Given
    from pigal_flask.mixins import CookiecutterMixin

    # When / Then
    assert issubclass(DomainManager, CookiecutterMixin)


# ------------------------------------------------
#  CURRENT DIR CHECKING
# ------------------------------------------------


@pytest.fixture
def manager():
    return DomainManager()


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


# ------------------------------------------------
#  EXTRA-CONTEXT BUILDING
# ------------------------------------------------


def test_create_context_builds_cookiecutter_context(manager):
    # Given
    root_dir = "C:/demos"
    directory = "any"
    name = "Some"

    # Then
    extra_context = manager._create_context(root_dir, directory, name=name)

    # Then
    assert extra_context == {
        "module_dir": directory,
        "module_name": name,
        "project_name": "demos",
    }


def test_create_context_generates_default_name(manager):
    # Given
    root_dir = "C:/demos"
    directory = "any_project"

    # Then
    extra_context = manager._create_context(root_dir, directory)

    # Then
    assert extra_context["module_name"] == "AnyProject"


# ------------------------------------------------
#  DOMAIN CREATION
# ------------------------------------------------


@pytest.fixture
def manager_before_creation(manager):
    # Given
    manager._check_root_dir = MagicMock()
    manager._create_context = MagicMock()
    manager.makedir = MagicMock()
    return manager


def test_create_domain_checks_root_dir(manager_before_creation):
    # Given
    manager = manager_before_creation
    root_dir = "C:/demos"

    # When
    manager.create_domain(root_dir, "any", name="Some")

    # Then
    manager._check_root_dir.assert_called_with(root_dir)


def test_create_domain_creates_extra_context(manager_before_creation):
    # Given
    manager = manager_before_creation
    root_dir = "C:/demos"

    # When
    manager.create_domain(root_dir, "any", name="Some")

    # Then
    manager._create_context.assert_called_with(root_dir, "any", name="Some")


@pytest.mark.parametrize(
    "template, expected",
    [
        ("basic", "ui"),
        ("standard", "db"),
        ("api", "api"),
        ("full", "ui"),
        ("full", "db"),
        ("full", "api"),
    ],
)
def test_create_domain_creates_module_dir(manager_before_creation, template, expected):
    # Given
    manager = manager_before_creation
    manager._create_context.return_value = {"x": 0}
    root_dir = os.path.abspath("C:/demos")
    domains_dir = os.path.join(root_dir, "domains")

    # When
    manager.create_domain(root_dir, "any", name="Some", template=template)

    # Then
    manager.makedir.assert_any_call(domains_dir, expected, {"x": 0}, replace=True)
