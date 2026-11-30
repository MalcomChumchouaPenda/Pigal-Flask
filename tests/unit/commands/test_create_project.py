import os
import pytest
from click.testing import CliRunner
from pigal_flask.commands import create_project


@pytest.fixture(scope="module")
def project_dir(tmp_path_factory, change_dir):
    # Given
    test_dir = tmp_path_factory.mktemp("test")
    runner = CliRunner()

    # When
    with change_dir(test_dir):
        runner.invoke(create_project, ["MyProject"])
    return test_dir / "MyProject"


def test_create_project_structure(project_dir):
    # Then
    assert os.path.isdir(project_dir)
    assert os.path.isdir(str(project_dir / "app"))
    assert os.path.isdir(str(project_dir / "migrations"))
    assert os.path.isdir(str(project_dir / "modules"))
    assert os.path.isdir(str(project_dir / "tests"))


def test_create_app_structure(project_dir):
    # Then
    app_dir = project_dir / "app"
    assert os.path.isdir(str(app_dir / "theme"))
    assert os.path.isfile(str(app_dir / "config.py"))
    assert os.path.isfile(str(app_dir / "extensions.py"))
    assert os.path.isfile(str(app_dir / "__init__.py"))


def test_create_app_theme(project_dir):
    # Then
    theme_dir = project_dir / "app/theme"
    assert os.path.isdir(str(theme_dir / "static"))
    assert os.path.isdir(str(theme_dir / "templates"))


def test_create_app_theme_layouts(project_dir):
    # Then
    template_dir = project_dir / "app/theme/templates"
    assert os.path.isfile(str(template_dir / "layouts/base.jinja"))
    assert os.path.isfile(str(template_dir / "layouts/landing.jinja"))
    assert os.path.isfile(str(template_dir / "layouts/dashboard.jinja"))


def test_create_app_theme_components(project_dir):
    # Then
    template_dir = project_dir / "app/theme/templates"
    assert os.path.isdir(str(template_dir / "components"))


def test_create_default_modules(project_dir):
    # Then
    modules_dir = project_dir / "modules"
    assert os.path.isdir(str(modules_dir / "home"))
    assert os.path.isdir(str(modules_dir / "auth"))


def test_create_home_module(project_dir):
    # Then
    home_dir = project_dir / "modules/home"
    assert os.path.isdir(str(home_dir / "static"))
    assert os.path.isdir(str(home_dir / "templates"))
    assert os.path.isfile(str(home_dir / "pages.py"))


def test_create_home_pages_templates(project_dir):
    # Then
    templates_dir = project_dir / "modules/home/templates/home"
    assert os.path.isfile(str(templates_dir / "index.jinja"))
    assert os.path.isfile(str(templates_dir / "dashboard.jinja"))


def test_create_auth_module(project_dir):
    # Then
    auth_dir = project_dir / "modules/auth"
    assert os.path.isdir(str(auth_dir / "static"))
    assert os.path.isdir(str(auth_dir / "templates"))
    assert os.path.isfile(str(auth_dir / "models.py"))
    assert os.path.isfile(str(auth_dir / "services.py"))
    assert os.path.isfile(str(auth_dir / "pages.py"))


def test_create_auth_pages_templates(project_dir):
    # Then
    templates_dir = project_dir / "modules/auth/templates/auth"
    assert os.path.isfile(str(templates_dir / "login.jinja"))
