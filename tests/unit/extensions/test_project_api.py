from unittest.mock import MagicMock
import pytest
from flask import Blueprint
from flask_restx import Api, Resource, fields
from pigal_flask.extensions import ProjectAPI
from pigal_flask.internals import ProjectLoaderMixin


def test_uses_project_loader_mixin():
    assert issubclass(ProjectAPI, ProjectLoaderMixin)


class FakeNamespace:
    pass


@pytest.fixture
def api(monkeypatch):
    # Given
    monkeypatch.setattr("pigal_flask.extensions.APINamespace", FakeNamespace)
    return ProjectAPI()


def test_has_api_namespace(api):
    # Then
    assert api.Namespace is FakeNamespace


def test_has_ressource_cls(api):
    # Then
    assert api.Resource is Resource


def test_has_fields_ref(api):
    # Then
    assert api.fields is fields


def test_has_private_preconfigured_blueprint(api):
    assert isinstance(api.blueprint, Blueprint)
    assert api.blueprint.name == "api"
    assert api.blueprint.import_name == "pigal_flask.extensions"
    assert api.blueprint.url_prefix == "/api"


def test_has_private_preconfigured_rest_api(api):
    assert isinstance(api._rest_api, Api)
    assert api._rest_api.app is api.blueprint


def test_add_namespaces_uses_private_rest_api(api):
    # Given
    ns = MagicMock()
    ns.name = "demo"
    inner_api = api._rest_api = MagicMock()

    # When
    api.add_namespace(ns)

    # Then
    inner_api.add_namespace.assert_called_with(ns, path="/demo")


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
def api_before_init(api):
    # Given
    api.load_project = MagicMock()
    api.add_namespace = MagicMock()
    api._rest_api = MagicMock()
    api.blueprint = MagicMock()
    return api


def test_init_app_updates_rest_api_title_and_version(app, api_before_init):
    # Given
    api = api_before_init

    # When
    api.init_app(app)

    # Then
    assert api._rest_api.title == "demo API"
    assert api._rest_api.version == "0.1"


def test_init_app_load_project(app, api_before_init):
    # Given
    api = api_before_init

    # When
    api.init_app(app)

    # Then
    api.load_project.assert_called_once_with(app)


def test_init_app_register_preconfigured_blueprint(app, api_before_init):
    # Given
    api = api_before_init
    api.app = MagicMock()

    # When
    api.init_app(app)

    # Then
    app.register_blueprint.assert_called_once_with(api.blueprint)


def test_init_app_registers_ressources_namespaces(app, api_before_init):
    # Given
    demo = MagicMock(ns=FakeNamespace())
    registry = MagicMock(resources={"demo": demo})
    api = api_before_init
    api.load_project.return_value = registry

    # When
    api.init_app(app)

    # Then
    api.add_namespace.assert_any_call(demo.ns)
