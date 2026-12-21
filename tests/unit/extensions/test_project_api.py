from unittest.mock import MagicMock
import pytest
from flask import Blueprint
from flask_restx import Api, Namespace, fields
from pigal_flask.extensions import ProjectAPI
from pigal_flask.utils import ProjectLoaderMixin


def test_uses_project_loader_mixin():
    assert issubclass(ProjectAPI, ProjectLoaderMixin)


@pytest.fixture
def api():
    # Given
    return ProjectAPI()


@pytest.fixture
def app():
    # Given
    app = MagicMock()
    app.config = {
        "PIGAL_PROJECT_NAME": "demo",
        "PIGAL_PROJECT_VERSION": "0.1",
    }
    return app


def test_prepare_rest_api_creates_api_blueprint(app, api):
    # When
    api._prepare_rest_api(app)

    # Then
    assert isinstance(api._api_bp, Blueprint)
    assert api._api_bp.name == "api"
    assert api._api_bp.import_name == "pigal_flask.extensions"
    assert api._api_bp.url_prefix == "/api"


def test_prepare_rest_api_creates_rest_api(app, api):
    # When
    api._prepare_rest_api(app)

    # Then
    assert isinstance(api._rest_api, Api)
    assert api._rest_api.app == api._api_bp
    assert api._rest_api.title == "demo API"
    assert api._rest_api.version == "0.1"


def test_register_resources_registers_namespace(app, api):
    # Given
    demo_resources = MagicMock(ns=Namespace("demo"))
    registry = MagicMock(resources={"demo": demo_resources})
    api._rest_api = MagicMock()

    # When
    api._register_resources(app, registry)

    # Then
    api._rest_api.add_namespace.assert_any_call(demo_resources.ns, path="/demo")


def test_register_resources_prefix_namespace_model(app, api):
    # Given
    ns = Namespace("demo")
    demo_resources = MagicMock(ns=ns)
    registry = MagicMock(resources={"demo": demo_resources})
    api._rest_api = MagicMock()

    # When
    # model = ns.model("User", {"id": fields.Integer})
    api._register_resources(app, registry)
    model = ns.model("User", {"id": fields.Integer})

    # Then
    assert "id" in model
    assert "demo_User" in ns.models
    assert model.name == "demo_User"


@pytest.fixture
def api_before_init(api):
    # Given
    api.load_project = MagicMock()
    api._prepare_rest_api = MagicMock()
    api._register_resources = MagicMock()
    return api


def test_init_app_load_project(app, api_before_init):
    # Given
    api = api_before_init

    # When
    api.init_app(app)

    # Then
    api.load_project.assert_called_once_with(app)


def test_init_app_prepares_rest_api(app, api_before_init):
    # Given
    api = api_before_init

    # When
    api.init_app(app)

    # Then
    api._prepare_rest_api.assert_called_once_with(app)


def test_init_app_registers_resources(app, api_before_init):
    # Given
    registry = MagicMock()
    api = api_before_init
    api.load_project.return_value = registry

    # When
    api.init_app(app)

    # Then
    api._register_resources.assert_called_once_with(app, registry)
