import os
import sys
from unittest.mock import MagicMock

import pytest
import pigal_flask as pkg
from pigal_flask import extensions as ext
from pigal_flask import exceptions as exc


@pytest.fixture
def project_manager(monkeypatch):
    MockAPI = MagicMock(return_value=MagicMock(spec=pkg.API))
    monkeypatch.setattr(pkg, "API", MockAPI)
    monkeypatch.setattr(ext, "RestXApi", MagicMock())
    project_manager = ext.ProjectManager()
    return project_manager


@pytest.fixture
def project_empty(tmp_path_factory, monkeypatch):
    # Given
    project_dir = tmp_path_factory.mktemp("fake")
    monkeypatch.syspath_prepend(str(project_dir))
    return project_dir


@pytest.fixture
def app_without_config(project_empty):
    # Given
    app = MagicMock()
    app.instance_path = str(project_empty / "app/__init__.py")
    return app


def test_init_app_requires_app_dir(project_manager, app_without_config, project_empty):
    # Given
    app = app_without_config
    modules_dir = project_empty / "modules"
    modules_dir.mkdir()

    # When
    with pytest.raises(exc.InvalidProjectStructure) as exc_info:
        project_manager.init_app(app)

    # Then
    err_msg = "'app' directory is required but not found"
    assert str(exc_info.value) == err_msg


def test_init_app_requires_modules_dir(project_manager, app_without_config, project_empty):
    # Given
    app = app_without_config
    app_dir = project_empty / "app"
    app_dir.mkdir()

    # When
    with pytest.raises(exc.InvalidProjectStructure) as exc_info:
        project_manager.init_app(app)

    # Then
    err_msg = "'modules' directory is required but not found"
    assert str(exc_info.value) == err_msg


@pytest.fixture
def project_minimal(project_empty):
    """project with app and modules dirs"""
    (project_empty / "app").mkdir()
    (project_empty / "modules").mkdir()
    yield project_empty
    for name in list(sys.modules):
        if name.startswith("modules"):
            sys.modules.pop(name)


@pytest.mark.usefixtures("project_minimal")
def test_init_app_requires_project_name(app_without_config, project_manager):
    # Given
    app = app_without_config
    app.config = {"PIGAL_PROJECT_VERSION": "1.0"}

    # When
    with pytest.raises(exc.InvalidProjectConfig) as exc_info:
        project_manager.init_app(app)

    # Then
    err_msg = "Configuration parameter 'PIGAL_PROJECT_NAME' is missing"
    assert str(exc_info.value) == err_msg


@pytest.mark.usefixtures("project_minimal")
def test_init_app_requires_project_version(app_without_config, project_manager):
    # Given
    app = app_without_config
    app_without_config.config = {"PIGAL_PROJECT_NAME": "test"}

    # When
    with pytest.raises(exc.InvalidProjectConfig) as exc_info:
        project_manager.init_app(app)

    # Then
    err_msg = "Configuration parameter 'PIGAL_PROJECT_VERSION' is missing"
    assert str(exc_info.value) == err_msg


AUTH_CODE = """
    \nclass TestAuth:
    \napi = API(__file__)
    """



@pytest.fixture
def app_with_config(app_without_config):
    """app with minimal config"""
    app = app_without_config
    app.config = {
        "PIGAL_PROJECT_NAME": "demo",
        "PIGAL_PROJECT_VERSION": "0.1",
    }
    return app



@pytest.mark.usefixtures("project_minimal")
def test_init_app_creates_api_blueprint(app_with_config, project_manager):
    # Given
    app = app_with_config

    # When
    project_manager.init_app(app)

    # Then
    api_bp = project_manager.api_bp
    assert api_bp.name == "api"
    assert api_bp.import_name == ext.__name__
    assert api_bp.url_prefix == "/api"


@pytest.mark.usefixtures("project_minimal")
def test_init_app_creates_main_api(app_with_config, project_manager):
    # Given
    app = app_with_config

    # When
    project_manager.init_app(app)

    # Then
    main_api = ext.RestXApi.return_value
    api_bp = project_manager.api_bp
    ext.RestXApi.assert_called_with(api_bp, title="demo API", version="0.1")
    app.register_blueprint.assert_any_call(api_bp)
    assert project_manager.project_api == main_api


@pytest.fixture
def project_with_modules(project_minimal):
    """project with private and public demo pages"""
    (project_minimal / "modules/demo").mkdir(parents=True)
    (project_minimal / "modules/_demo").mkdir(parents=True)
    return project_minimal


PAGES_CODE = """
    \nfrom flask import Blueprint
    \nbp = Blueprint('demo', __name__)
    """


def test_init_app_registers_pages_blueprint(app_with_config, project_minimal, project_manager):
    # Given
    app = app_with_config
    project_dir = project_minimal
    (project_dir / "modules/demo").mkdir(parents=True)
    (project_dir / "modules/demo/pages.py").write_text(PAGES_CODE)

    # When
    project_manager.init_app(app)

    # Then
    pages_module = sys.modules['modules.demo.pages']
    app.register_blueprint.assert_any_call(pages_module.bp, url_prefix="/demo")


def test_init_app_registers_home_bp_with_no_prefix(app_with_config, project_minimal, project_manager):
    # Given
    app = app_with_config
    project_dir = project_minimal
    (project_dir / "modules/home").mkdir(parents=True)
    (project_dir / "modules/home/pages.py").write_text(PAGES_CODE)

    # When
    project_manager.init_app(app)

    # Then
    pages_module = sys.modules['modules.home.pages']
    app.register_blueprint.assert_any_call(pages_module.bp, url_prefix="/")


def test_ignore_private_module_ui(app_with_config, project_minimal, project_manager):
    # Given
    app = app_with_config
    project_dir = project_minimal
    (project_dir / "modules/_demo").mkdir(parents=True)
    (project_dir / "modules/_demo/pages.py").touch()

    # When
    project_manager.init_app(app)

    # Then
    assert 'modules._demo.pages' not in sys.modules



API_CODE = """
    \nfrom pigal_flask import API
    \napi = API(__file__)
    """


def test_register_module_api_as_namespace(app_with_config, project_minimal, project_manager):
    # Given
    app = app_with_config
    project_dir = project_minimal
    (project_dir / "modules/demo").mkdir(parents=True)
    (project_dir / "modules/demo/resources.py").write_text(API_CODE)

    # When
    project_manager.init_app(app)

    # Then
    path = "/demo/v0"
    module_api = pkg.API.return_value
    main_api = ext.RestXApi.return_value
    main_api.add_namespace.assert_any_call(module_api, path=path)


def test_ignore_private_module_api(app_with_config, project_minimal, project_manager):
    # Given
    app = app_with_config
    project_dir = project_minimal
    (project_dir / "modules/_demo").mkdir(parents=True)
    (project_dir / "modules/_demo/resources.py").write_text(API_CODE)

    # When
    project_manager.init_app(app)

    # Then
    with pytest.raises(AssertionError):
        path = "/_demo/v0"
        main_api = ext.RestXApi.return_value
        module_api = pkg.API.return_value
        print("testing", main_api, module_api, path)
        main_api.add_namespace.assert_any_call(module_api, path=path)


def test_ignore_invalid_module_api(app_with_config, project_minimal, project_manager):
    # Given
    app = app_with_config
    project_dir = project_minimal
    (project_dir / "modules/demo").mkdir(parents=True)
    (project_dir / "modules/demo/resources.py").write_text("api = object()")

    # When
    with pytest.raises(exc.InvalidApi) as exc_info:
        project_manager.init_app(app)

    # Then
    err_msg = "modules.demo.resources.api "
    err_msg += "is not an instance of API"
    assert str(exc_info.value) == err_msg
