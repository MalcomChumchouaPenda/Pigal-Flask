import os
import pytest
from unittest.mock import MagicMock
from pigal_flask.managers import ProjectManager


# ------------------------------------------------
#  HIERARCHY
# ------------------------------------------------


def test_extends_name_provider_mixin():
    # Given
    from pigal_flask.mixins import NameProviderMixin

    # When / Then
    assert issubclass(ProjectManager, NameProviderMixin)


def test_extends_project_builder_mixin():
    # Given
    from pigal_flask.mixins import ProjectBuilderMixin

    # When / Then
    assert issubclass(ProjectManager, ProjectBuilderMixin)


def test_extends_project_builder_mixin():
    # Given
    from pigal_flask.mixins import ProjectCheckerMixin

    # When / Then
    assert issubclass(ProjectManager, ProjectCheckerMixin)


# ------------------------------------------------
#  EXTRA-CONTEXT BUILDING
# ------------------------------------------------


@pytest.fixture
def manager():
    # Given
    return ProjectManager()


def test_create_context_builds_cookiecutter_context(manager):
    # Given
    directory = "any"
    name = "Some"
    version = "2.0"

    # Then
    extra_context = manager.create_context(directory, version, name=name)

    # Then
    assert extra_context == {
        "project_dir": directory,
        "project_name": name,
        "project_version": version,
    }


def test_create_context_generates_default_name(manager):
    # Given
    directory = "any_project"
    version = "2.0"

    # Then
    extra_context = manager.create_context(directory, version)

    # Then
    assert extra_context["project_name"] == "AnyProject"


# ------------------------------------------------
#  PROJECT CREATION
# ------------------------------------------------


@pytest.fixture
def manager_before_creation(manager):
    # Given
    manager.create_context = MagicMock()
    manager.makedir = MagicMock()
    return manager


def test_create_project_creates_extra_context(manager_before_creation):
    # Given
    manager = manager_before_creation
    root_dir = "C:/demos"

    # When
    manager.create_project(root_dir, "any", "1.0", name="Any", template="some")

    # Then
    manager.create_context.assert_called_with("any", "1.0", name="Any")


def test_create_project_makedir_with_instance_template(manager_before_creation):
    # Given
    manager = manager_before_creation
    manager.create_context.return_value = {"x": 0}
    root_dir = "C:/demos"

    # When
    manager.create_project(root_dir, "any", "1.0", name="Any", template="instance")

    # Then
    manager.makedir.assert_any_call(root_dir, "project-instance", {"x": 0})


def test_create_project_makedir_with_factory_template(manager_before_creation):
    # Given
    manager = manager_before_creation
    manager.create_context.return_value = {"x": 0}
    root_dir = "C:/demos"

    # When
    manager.create_project(root_dir, "any", "1.0", name="Any", template="factory")

    # Then
    manager.makedir.assert_any_call(root_dir, "project-factory", {"x": 0})


@pytest.mark.parametrize("domain", ["domain-auth", "domain-home"])
def test_create_project_makedir_for_default_domains(manager_before_creation, domain):
    # Given
    manager = manager_before_creation
    manager.create_context.return_value = {"x": 0}
    root_dir = "C:/demos"
    domains_dir = os.path.join(root_dir, "any", "domains")

    # When
    manager.create_project(root_dir, "any", "1.0", name="Any", template="some")

    # Then
    manager.makedir.assert_any_call(domains_dir, domain, {"x": 0}, replace=True)


def test_create_project_makedir_for_base_theme(manager_before_creation):
    # Given
    manager = manager_before_creation
    manager.create_context.return_value = {"x": 0}
    root_dir = os.path.abspath("C:/demos")
    themes_dir = os.path.join(root_dir, "any", "themes")

    # When
    manager.create_project(root_dir, "any", "1.0", name="Any", template="some")

    # Then
    manager.makedir.assert_any_call(
        themes_dir, "theme-bootstrap", {"theme_dir": "base"}, replace=True
    )


# ------------------------------------------------
#  DB USER CREATION
# ------------------------------------------------

CONFIG_CODE = """
    \nclass Config:
    \n    PIGAL_DB_AUTHENTICATION_CLASS = "security.DBSecurity"
"""

SECURITY_CODE = """
    \nclass DBSecurity:
    \n    def create_default_user(self, name, pwd):
    \n        return name, pwd, "success"
"""


@pytest.fixture
def project_dir(tmp_path, monkeypatch):
    # Given
    project_dir = tmp_path / "project"
    project_dir.mkdir()
    (project_dir / "app").mkdir()
    (project_dir / "__init__.py").touch()
    (project_dir / "app/config.py").write_text(CONFIG_CODE)
    (project_dir / "security.py").write_text(SECURITY_CODE)
    monkeypatch.syspath_prepend(str(project_dir))
    return project_dir


def test_create_dbuser_by_using_configured_db_auth(manager, project_dir):
    # Given
    manager.project_dir = project_dir

    # When
    result = manager.create_dbuser("admin", "secret")

    # Then
    assert result == ("admin", "secret", "success")
