import os
import pytest
from unittest.mock import MagicMock
from pigal_flask.managers import DomainManager
from pigal_flask.exceptions import InvalidCommandContext


# ------------------------------------------------
#  HIERARCHY
# ------------------------------------------------


def test_extends_name_provider_mixin():
    # Given
    from pigal_flask.mixins import NameProviderMixin

    # When / Then
    assert issubclass(DomainManager, NameProviderMixin)


def test_extends_project_builder_mixin():
    # Given
    from pigal_flask.mixins import ProjectBuilderMixin

    # When / Then
    assert issubclass(DomainManager, ProjectBuilderMixin)


def test_extends_project_checker_mixin():
    # Given
    from pigal_flask.mixins import ProjectCheckerMixin

    # When / Then
    assert issubclass(DomainManager, ProjectCheckerMixin)


# ------------------------------------------------
#  EXTRA-CONTEXT BUILDING
# ------------------------------------------------


@pytest.fixture
def manager():
    return DomainManager()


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
    manager.check_project_dir = MagicMock()
    manager._create_context = MagicMock()
    manager.makedir = MagicMock()
    return manager


def test_create_domain_checks_root_dir_is_project_dir(manager_before_creation):
    # Given
    manager = manager_before_creation
    manager.check_project_dir.return_value = False
    root_dir = "C:/demos"

    # When / Then
    match_ = "create-domain must be executed from project dir"
    with pytest.raises(InvalidCommandContext, match=match_):
        manager.create_domain(root_dir, "any", name="Some")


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
