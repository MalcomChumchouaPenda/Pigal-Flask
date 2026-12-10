import os
import sys
from unittest.mock import MagicMock

import pytest
from flask import Blueprint
from flask_restx import Namespace, fields
from pigal_flask import extensions as ext


@pytest.fixture
def project_manager(monkeypatch):
    # Given
    monkeypatch.setattr(ext.Api, "add_namespace", MagicMock())
    return ext.ProjectManager()


def test_has_private_registry(project_manager):
    # Then
    assert project_manager._registry is None


def test_has_private_checker(project_manager):
    # Then
    assert project_manager._checker is None


@pytest.fixture
def app():
    # Given
    app = MagicMock()
    app.config = {
        "PIGAL_PROJECT_NAME": "demo",
        "PIGAL_PROJECT_VERSION": "0.1",
    }
    return app


@pytest.fixture
def registry_cls(monkeypatch):
    # Given
    registry = MagicMock()
    registry_cls = MagicMock(return_value=registry)
    monkeypatch.setattr("pigal_flask.extensions.ModuleRegistry", registry_cls)
    return registry_cls


def test_inspect_project_creates_registry(app, registry_cls, project_manager):
    # When
    project_manager._inspect_project(app)

    # Then
    registry_cls.assert_called_once()


def test_inspect_project_registers_registry(app, registry_cls, project_manager):
    # Given
    registry = registry_cls.return_value

    # When
    project_manager._inspect_project(app)

    # Then
    assert project_manager._registry is registry


def test_inspect_project_uses_registry(app, registry_cls, project_manager):
    # Given
    registry = registry_cls.return_value

    # When
    project_manager._inspect_project(app)

    # Then
    registry.inspect_app.assert_called_once_with(app)


@pytest.fixture
def checker_cls(monkeypatch):
    # Given
    checker = MagicMock()
    checker_cls = MagicMock(return_value=checker)
    monkeypatch.setattr("pigal_flask.extensions.ProjectChecker", checker_cls)
    return checker_cls


def test_check_project_creates_checker(app, checker_cls, project_manager):
    # When
    project_manager._check_project(app)

    # Then
    checker_cls.assert_called_once()


def test_check_project_registers_checker(app, checker_cls, project_manager):
    # Given
    checker = checker_cls.return_value

    # When
    project_manager._check_project(app)

    # Then
    assert project_manager._checker is checker


def test_check_project_uses_checker(app, checker_cls, project_manager):
    # Given
    checker = checker_cls.return_value

    # When
    project_manager._check_project(app)

    # Then
    checker.check_project.assert_called_once_with(app)


def test_prepare_rest_api_creates_api_blueprint(app, project_manager):
    # When
    project_manager._prepare_rest_api(app)

    # Then
    api_bp = project_manager.api_bp
    assert api_bp.name == "api"
    assert api_bp.import_name == ext.__name__
    assert api_bp.url_prefix == "/api"


def test_prepare_rest_api_creates_rest_api(app, project_manager):
    # When
    project_manager._prepare_rest_api(app)

    # Then
    api_bp = project_manager.api_bp
    api = project_manager.api
    assert api.app == api_bp
    assert api.title == "demo API"
    assert api.version == "0.1"


def test_prepare_rest_api_registers_api_blueprint(app, project_manager):
    # When
    project_manager._prepare_rest_api(app)

    # Then
    api_bp = project_manager.api_bp
    app.register_blueprint.assert_any_call(api_bp)


def test_register_pages_registers_blueprint(app, project_manager):
    # Given
    demo_pages = MagicMock(bp=Blueprint("demo", "test.demo"))
    project_manager._registry = MagicMock(pages={"demo": demo_pages})

    # When
    project_manager._register_pages(app)

    # Then
    app.register_blueprint.assert_any_call(demo_pages.bp, url_prefix="/demo")


def test_register_pages_configures_blueprint(app, project_manager):
    # Given
    demo_pages = MagicMock(bp=Blueprint("demo", "test.demo"))
    project_manager._registry = MagicMock(pages={"demo": demo_pages})

    # When
    project_manager._register_pages(app)

    # Then
    assert demo_pages.bp.template_folder == "./templates"


def test_register_pages_registers_home_with_no_prefix(app, project_manager):
    # Given
    home_pages = MagicMock(bp=Blueprint("home", "test.home"))
    project_manager._registry = MagicMock(pages={"home": home_pages})

    # When
    project_manager._register_pages(app)

    # Then
    app.register_blueprint.assert_any_call(home_pages.bp, url_prefix="/")


def test_register_resources_registers_namespace(app, project_manager):
    # Given
    demo_resources = MagicMock(ns=Namespace("demo"))
    project_manager._registry = MagicMock(resources={"demo": demo_resources})
    api = project_manager.api = MagicMock()

    # When
    project_manager._register_resources(app)

    # Then
    api.add_namespace.assert_any_call(demo_resources.ns, path="/demo")


def test_register_resources_prefix_namespace_model(app, project_manager):
    # Given
    ns = Namespace("demo")
    demo_resources = MagicMock(ns=ns)
    project_manager._registry = MagicMock(resources={"demo": demo_resources})
    project_manager.api = MagicMock()

    # When
    project_manager._register_resources(app)
    model = ns.model("User", {"id": fields.Integer})

    # Then
    assert "id" in model
    assert "demo_User" in ns.models
    assert model.name == "demo_User"


@pytest.fixture
def project_manager_before_init(project_manager):
    # Given
    project_manager._check_project = MagicMock()
    project_manager._inspect_project = MagicMock()
    project_manager._prepare_rest_api = MagicMock()
    project_manager._register_resources = MagicMock()
    project_manager._register_pages = MagicMock()
    return project_manager


def test_init_app_checks_project(app, project_manager_before_init):
    # Given
    project_manager = project_manager_before_init

    # When
    project_manager.init_app(app)

    # Then
    project_manager._check_project.assert_called_once_with(app)


def test_init_app_inspects_project(app, project_manager_before_init):
    # Given
    project_manager = project_manager_before_init

    # When
    project_manager.init_app(app)

    # Then
    project_manager._inspect_project.assert_called_once_with(app)


def test_init_app_prepares_rest_api(app, project_manager_before_init):
    # Given
    project_manager = project_manager_before_init

    # When
    project_manager.init_app(app)

    # Then
    project_manager._prepare_rest_api.assert_called_once_with(app)


def test_init_app_registers_pages(app, project_manager_before_init):
    # Given
    project_manager = project_manager_before_init

    # When
    project_manager.init_app(app)

    # Then
    project_manager._register_pages.assert_called_once_with(app)


def test_init_app_registers_resources(app, project_manager_before_init):
    # Given
    project_manager = project_manager_before_init

    # When
    project_manager.init_app(app)

    # Then
    project_manager._register_resources.assert_called_once_with(app)
