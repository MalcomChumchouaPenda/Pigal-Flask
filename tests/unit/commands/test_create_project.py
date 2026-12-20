import os
import pytest
from click.testing import CliRunner
from pigal_flask.commands import create_project


@pytest.fixture(scope="module")
def root_dir(tmp_path_factory):
    # Given
    root_dir = tmp_path_factory.mktemp("test")
    return root_dir


def test_create_project_structure(root_dir, change_dir):
    # Given
    runner = CliRunner()
    project_dir = root_dir / "my_project"

    # When
    with change_dir(root_dir):
        runner.invoke(create_project, ["my_project"])

    # Then
    assert os.path.isdir(project_dir)
    assert os.path.isdir(str(project_dir / "app"))
    assert os.path.isdir(str(project_dir / "migrations"))
    assert os.path.isdir(str(project_dir / "modules"))
    assert os.path.isdir(str(project_dir / "tests"))


def test_create_app_structure(root_dir, change_dir):
    # Given
    runner = CliRunner()
    app_dir = root_dir / "my_project/app"

    # When
    with change_dir(root_dir):
        runner.invoke(create_project, ["my_project"])

    # Then
    assert os.path.isdir(str(app_dir / "theme"))
    assert os.path.isfile(str(app_dir / "config.py"))
    assert os.path.isfile(str(app_dir / "extensions.py"))
    assert os.path.isfile(str(app_dir / "__init__.py"))


def test_create_app_default_config(root_dir, change_dir):
    # Given
    runner = CliRunner()
    file_name = root_dir / "my_project/app/config.py"

    # When
    with change_dir(root_dir):
        runner.invoke(create_project, ["my_project"])
        with open(file_name, "rt") as file:
            code = file.read()

    # Then
    assert 'PIGAL_PROJECT_NAME = "MyProject"' in code
    assert 'PIGAL_PROJECT_VERSION = "1.0"' in code


def test_create_app_theme(root_dir, change_dir):
    # Given
    runner = CliRunner()
    theme_dir = root_dir / "my_project/app/theme"

    # When
    with change_dir(root_dir):
        runner.invoke(create_project, ["my_project"])

    # Then
    assert os.path.isdir(str(theme_dir / "static"))
    assert os.path.isdir(str(theme_dir / "templates"))


def test_create_app_theme_layouts(root_dir, change_dir):
    # Given
    runner = CliRunner()
    template_dir = root_dir / "my_project/app/theme/templates"

    # When
    with change_dir(root_dir):
        runner.invoke(create_project, ["my_project"])

    # Then
    assert os.path.isfile(str(template_dir / "layouts/auth.jinja"))
    assert os.path.isfile(str(template_dir / "layouts/public.jinja"))
    assert os.path.isfile(str(template_dir / "layouts/dashboard.jinja"))


def test_create_app_theme_components(root_dir, change_dir):
    # Given
    runner = CliRunner()
    template_dir = root_dir / "my_project/app/theme/templates"

    # When
    with change_dir(root_dir):
        runner.invoke(create_project, ["my_project"])

    # Then
    assert os.path.isdir(str(template_dir / "components"))


def test_create_default_modules(root_dir, change_dir):
    # Given
    runner = CliRunner()
    modules_dir = root_dir / "my_project/modules"

    # When
    with change_dir(root_dir):
        runner.invoke(create_project, ["my_project"])

    # Then
    assert os.path.isdir(str(modules_dir / "home"))
    assert os.path.isdir(str(modules_dir / "auth"))


def test_create_home_module(root_dir, change_dir):
    # Given
    runner = CliRunner()
    home_dir = root_dir / "my_project/modules/home"

    # When
    with change_dir(root_dir):
        runner.invoke(create_project, ["my_project"])

    # Then
    assert os.path.isdir(str(home_dir / "static"))
    assert os.path.isdir(str(home_dir / "templates"))
    assert os.path.isfile(str(home_dir / "pages.py"))


def test_create_home_pages_templates(root_dir, change_dir):
    # Given
    runner = CliRunner()
    templates_dir = root_dir / "my_project/modules/home/templates/home"

    # When
    with change_dir(root_dir):
        runner.invoke(create_project, ["my_project"])

    # Then
    assert os.path.isfile(str(templates_dir / "index.jinja"))
    assert os.path.isfile(str(templates_dir / "dashboard.jinja"))


def test_create_auth_module(root_dir, change_dir):
    # Given
    runner = CliRunner()
    auth_dir = root_dir / "my_project/modules/auth"

    # When
    with change_dir(root_dir):
        runner.invoke(create_project, ["my_project"])

    # Then
    assert os.path.isdir(str(auth_dir / "static"))
    assert os.path.isdir(str(auth_dir / "templates"))
    assert os.path.isfile(str(auth_dir / "models.py"))
    assert os.path.isfile(str(auth_dir / "services.py"))
    assert os.path.isfile(str(auth_dir / "pages.py"))


def test_create_auth_pages_templates(root_dir, change_dir):
    # Given
    runner = CliRunner()
    templates_dir = root_dir / "my_project/modules/auth/templates/auth"

    # When
    with change_dir(root_dir):
        runner.invoke(create_project, ["my_project"])

    # Then
    assert os.path.isfile(str(templates_dir / "login.jinja"))
