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


def test_create_app_config_file(project_dir):
    # When
    file_name = project_dir / "app/config.py"
    with open(file_name, "rt") as file:
        code = file.read()

    # Then
    assert "class Config:" in code
    assert '    DEBUG = False' in code
    assert '    PIGAL_PROJECT_NAME = "MyProject"' in code
    assert '    PIGAL_PROJECT_VERSION = "0.0"' in code


def test_create_app_extensions_file(project_dir):
    # When
    file_name = project_dir / "app/extensions.py"
    with open(file_name, "rt") as file:
        code = file.read()

    # Then
    assert "from flask_login import LoginManager" in code
    assert "from pigal_flask import ProjectManager" in code
    assert "project_manager = ProjectManager()" in code
    assert "login_manager = LoginManager()" in code
    assert "login_manager.login_view = 'auth.login'" in code


def test_create_app_init_file(project_dir):
    # When
    file_name = project_dir / "app/__init__.py"
    with open(file_name, "rt") as file:
        code = file.read()

    # Then
    assert "from flask import Flask" in code
    assert "from .config import Config" in code
    assert "from .extensions import project_manager" in code
    assert "app = Flask" in code
    assert 'template_folder="theme/templates"' in code
    assert 'static_folder="theme/static"' in code
    assert "app.config.from_object(Config)" in code
    assert "login_manager.init_app(app)" in code
    assert "project_manager.init_app(app)" in code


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


def test_create_home_pages_routes(project_dir):
    # When
    file_name = project_dir / "modules/home/pages.py"
    with open(file_name, "rt") as file:
        code = file.read()

    # Then
    assert "from pigal_flask import UI" in code
    assert "ui = UI(__name__)" in code


def test_create_home_pages_templates(project_dir):  
    # Then
    templates_dir = project_dir / "modules/home/templates/home"
    assert os.path.isfile(str(templates_dir / "index.html"))
    assert os.path.isfile(str(templates_dir / "dashboard.html"))


def test_create_auth_module(project_dir):
    # Then
    auth_dir = project_dir / "modules/auth"
    assert os.path.isdir(str(auth_dir / "static"))
    assert os.path.isdir(str(auth_dir / "templates"))
    assert os.path.isfile(str(auth_dir / "models.py"))
    assert os.path.isfile(str(auth_dir / "services.py"))
    assert os.path.isfile(str(auth_dir / "pages.py"))


def test_create_auth_pages_routes(project_dir):
    # When
    file_name = project_dir / "modules/auth/pages.py"
    with open(file_name, "rt") as file:
        code = file.read()

    # Then
    assert "from pigal_flask import UI" in code
    assert "ui = UI(__name__)" in code


def test_create_auth_pages_templates(project_dir):
    # Then
    templates_dir = project_dir / "modules/auth/templates/auth"
    assert os.path.isfile(str(templates_dir / "login.html"))


def test_create_auth_models(project_dir):
    # When
    file_name = project_dir / "modules/auth/models.py"
    with open(file_name, "rt") as file:
        code = file.read()

    # Then
    assert "from flask_login import UserMixin" in code
    assert "class User(UserMixin):" in code
    assert "    def __init__(self, id, username):" in code
    assert "        self.id = id" in code
    assert "        self.username = username" in code
    assert 'USERS = {"admin": User(1, "admin")}' in code


def test_create_auth_services(project_dir):
    # When
    file_name = project_dir / "modules/auth/services.py"
    with open(file_name, "rt") as file:
        code = file.read()

    # Then
    assert "from app.extensions import login_manager" in code
    assert "from .models import USERS" in code
    assert "@login_manager.user_loader" in code
    assert "def load_user(user_id):" in code
    assert "    for user in USERS.values():" in code
    assert "        if user.get_id() == user_id:" in code
    assert "            return user" in code

