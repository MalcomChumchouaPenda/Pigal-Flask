import os
import pytest
from click.testing import CliRunner
from pigal_flask.commands import create_project


@pytest.fixture(scope="module")
def basic_project(tmp_path_factory, change_dir):
    # Given
    test_dir = tmp_path_factory.mktemp("test")
    runner = CliRunner()

    # When
    with change_dir(test_dir):
        result = runner.invoke(create_project, ["my_project"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    assert result.exit_code == 0
    return test_dir / "my_project"


def test_creates_project_structure(basic_project):
    # Then
    assert os.path.isdir(basic_project)
    assert os.path.isdir(str(basic_project / "app"))
    assert os.path.isdir(str(basic_project / "databases"))
    assert os.path.isdir(str(basic_project / "migrations"))
    assert os.path.isdir(str(basic_project / "domains"))
    assert os.path.isdir(str(basic_project / "themes"))
    assert os.path.isdir(str(basic_project / "tests"))


def test_creates_app_structure(basic_project):
    # Then
    app_dir = basic_project / "app"
    assert os.path.isdir(str(app_dir / "static"))
    assert os.path.isdir(str(app_dir / "templates"))
    assert os.path.isfile(str(app_dir / "config.py"))
    assert os.path.isfile(str(app_dir / "extensions.py"))
    assert os.path.isfile(str(app_dir / "__init__.py"))


def test_creates_app_default_config(basic_project):
    # Given
    uri_template = "sqlite:///{project_dir}/databases/{module_id}.db"

    # When
    file_name = basic_project / "app/config.py"
    with open(file_name, "rt") as file:
        code = file.read()

    # Then
    assert 'PIGAL_PROJECT_NAME = "MyProject"' in code
    assert 'PIGAL_PROJECT_VERSION = "1.0"' in code
    assert f'PIGAL_DB_URI_TEMPLATE = "{uri_template}"' in code


def test_creates_default_theme(basic_project):
    # Then
    theme_dir = basic_project / "themes/default"
    assert os.path.isdir(str(theme_dir / "static"))
    assert os.path.isdir(str(theme_dir / "templates"))
    assert os.path.isfile(str(theme_dir / "theme.py"))


def test_creates_default_theme_layouts(basic_project):
    # Then
    template_dir = basic_project / "themes/default/templates"
    assert os.path.isfile(str(template_dir / "default/auth.jinja"))
    assert os.path.isfile(str(template_dir / "default/public.jinja"))
    assert os.path.isfile(str(template_dir / "default/dashboard.jinja"))


def test_creates_default_domains(basic_project):
    # Then
    domains_dir = basic_project / "domains"
    assert os.path.isdir(str(domains_dir / "home"))
    assert os.path.isdir(str(domains_dir / "auth"))


def test_creates_home_module(basic_project):
    # Then
    home_dir = basic_project / "domains/home"
    assert os.path.isdir(str(home_dir / "static"))
    assert os.path.isdir(str(home_dir / "templates"))
    assert os.path.isfile(str(home_dir / "pages.py"))


def test_creates_home_pages_templates(basic_project):
    # Then
    templates_dir = basic_project / "domains/home/templates/home"
    assert os.path.isfile(str(templates_dir / "index.jinja"))
    assert os.path.isfile(str(templates_dir / "dashboard.jinja"))


def test_creates_auth_module(basic_project):
    # Then
    auth_dir = basic_project / "domains/auth"
    assert os.path.isdir(str(auth_dir / "static"))
    assert os.path.isdir(str(auth_dir / "templates"))
    assert os.path.isfile(str(auth_dir / "models.py"))
    assert os.path.isfile(str(auth_dir / "defaults.py"))
    assert os.path.isfile(str(auth_dir / "services.py"))
    assert os.path.isfile(str(auth_dir / "pages.py"))


def test_creates_auth_pages_templates(basic_project):
    # Then
    templates_dir = basic_project / "domains/auth/templates/auth"
    assert os.path.isfile(str(templates_dir / "login.jinja"))


@pytest.fixture(scope="module")
def custom_project(tmp_path_factory, change_dir):
    # Given
    test_dir = tmp_path_factory.mktemp("test")
    custom_args = ["--name", "MyCustomProject"]
    custom_args += ["--version", "2.0"]
    runner = CliRunner()

    # When
    with change_dir(test_dir):
        result = runner.invoke(create_project, ["my_project"] + custom_args)

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    assert result.exit_code == 0
    return test_dir / "my_project"


def test_creates_app_with_custom_config(custom_project):
    # When
    file_name = custom_project / "app/config.py"
    with open(file_name, "rt") as file:
        code = file.read()

    # Then
    assert 'PIGAL_PROJECT_NAME = "MyCustomProject"' in code
    assert 'PIGAL_PROJECT_VERSION = "2.0"' in code
