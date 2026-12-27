import pytest
from unittest.mock import MagicMock
from flask import Blueprint
from flask_restx import Api, Resource, fields
from pigal_flask.extensions import ProjectAPI


# ----------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_extends_rbac_error_handler_mixin():
    # Given
    from pigal_flask.mixins import RBACErrorHandlerMixin

    # Then
    assert issubclass(ProjectAPI, RBACErrorHandlerMixin)


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


class FakeNamespace:
    pass


class FakeService:
    pass


@pytest.fixture
def before_instanciation(monkeypatch):
    # Given
    init_method_name = "init_rbac_error_handlers"
    mixin_name = "pigal_flask.extensions.RBACErrorHandlerMixin"
    monkeypatch.setattr(f"{mixin_name}.{init_method_name}", MagicMock())
    monkeypatch.setattr("pigal_flask.extensions.APINamespace", FakeNamespace)
    monkeypatch.setattr("pigal_flask.extensions.APIService", FakeService)


@pytest.mark.usefixtures("before_instanciation")
def test_can_be_instantiated_with_registry():
    # Given
    registry = MagicMock()

    # When
    api = ProjectAPI(registry=registry)

    # Then
    assert api.registry is registry


@pytest.fixture
def api(before_instanciation):
    # Given
    before_instanciation
    return ProjectAPI()


def test_has_api_namespace(api):
    # Then
    assert api.Namespace is FakeNamespace


def test_has_api_service(api):
    # Then
    assert api.Service is FakeService


def test_has_ressource_cls(api):
    # Then
    assert api.Resource is Resource


def test_has_fields_ref(api):
    # Then
    assert api.fields is fields


def test_has_private_preconfigured_blueprint(api):
    # Then
    assert isinstance(api.blueprint, Blueprint)
    assert api.blueprint.name == "api"
    assert api.blueprint.import_name == "pigal_flask.extensions"
    assert api.blueprint.url_prefix == "/api"


def test_has_private_preconfigured_rest_api(api):
    # Then
    assert isinstance(api._rest_api, Api)
    assert api._rest_api.app is api.blueprint


def test_calls_init_rbac_error_handlers(api):
    # Then
    api.init_rbac_error_handlers.assert_called_once()


# ----------------------------------------------------
#  SIGNAL MANAGEMENT
# ----------------------------------------------------


def test_signal_returns_blinker_signal(api):
    # Given
    from blinker import Signal

    # When
    signal = api.signal("auth.user_created")

    # Then
    assert isinstance(signal, Signal)


def test_signal_returns_same_instance_for_same_name(api):
    # When
    first = api.signal("auth.user_created")
    second = api.signal("auth.user_created")

    # Then
    assert first is second


def test_signal_returns_different_instances_for_different_names(api):
    # When
    first = api.signal("auth.user_created")
    second = api.signal("auth.user_deleted")

    # Then
    assert first is not second


# ----------------------------------------------------
#  PROJECT LOADING
# ----------------------------------------------------


@pytest.fixture
def registry():
    # Given
    registry = MagicMock()
    registry.load_modules.return_value = []
    registry.find_instances.return_value = []
    registry.find_subclasses.return_value = []
    return registry


class FakeRBACMixin:
    pass


@pytest.fixture
def api_before_load(api, monkeypatch):
    # Given
    monkeypatch.setattr("pigal_flask.extensions.RBACMixin", FakeRBACMixin)
    api.add_namespace = MagicMock()
    return api


def test_load_project_finds_project_rbac(api_before_load, app, registry):
    # Given
    api = api_before_load

    # When
    api.load_project(app, registry)

    # Then
    registry.find_subclasses.assert_called_with("modules/auth/services", FakeRBACMixin)


def test_load_project_creates_rbac_with_found_classes(api_before_load, app, registry):
    # Given
    api = api_before_load
    rbac_cls = MagicMock()
    registry.find_subclasses.return_value = [rbac_cls]

    # When
    api.load_project(app, registry)

    # Then
    assert api.rbac is rbac_cls.return_value


def test_load_project_finds_api_namespaces(api_before_load, app, registry):
    # Given
    api = api_before_load

    # When
    api.load_project(app, registry)

    # Then
    registry.find_instances.assert_called_with("modules.*/resources", FakeNamespace)


def test_load_project_adds_api_namespaces(api_before_load, app, registry):
    # Given
    api = api_before_load
    ns = MagicMock()
    registry.find_instances.return_value = [ns]

    # When
    api.load_project(app, registry)

    # Then
    api.add_namespace.assert_any_call(ns)


# ----------------------------------------------------
#  NAMESPACE MANAGEMENT
# ----------------------------------------------------


@pytest.fixture
def api_without_namespaces(api):
    # Given
    api._rest_api = MagicMock()
    api.rbac = MagicMock()
    return api


def test_add_namespaces_uses_private_rest_api(api_without_namespaces):
    # Given
    api = api_without_namespaces
    ns = MagicMock()
    ns.name = "my_demo"
    ns.path = "/my-demo"

    # When
    api.add_namespace(ns)

    # Then
    api._rest_api.add_namespace.assert_called_with(ns, path="/my-demo")


def test_add_namespaces_sets_namespace_rbac_error_handler(api_without_namespaces):
    # Given
    api = api_without_namespaces
    ns = MagicMock()
    ns.name = "demo"

    # When
    api.add_namespace(ns)

    # Then
    assert ns.rbac_error_handler is api


def test_add_namespaces_sets_namespace_rbac(api_without_namespaces):
    # Given
    api = api_without_namespaces
    ns = MagicMock()
    ns.name = "demo"

    # When
    api.add_namespace(ns)

    # Then
    assert ns.rbac is api.rbac


# ----------------------------------------------------
#  APP INITIATOR
# ----------------------------------------------------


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
    api.registry = MagicMock()
    return api


def test_init_app_updates_rest_api_title_and_version(app, api_before_init):
    # Given
    api = api_before_init

    # When
    api.init_app(app)

    # Then
    assert api._rest_api.title == "demo API"
    assert api._rest_api.version == "0.1"


def test_init_app_loads_project_if_registry(app, api_before_init):
    # Given
    api = api_before_init
    api.registry = MagicMock()

    # When
    api.init_app(app)

    # Then
    api.load_project.assert_called_once_with(app, api.registry)


def test_init_app_doesnt_load_project_if_no_registry(app, api_before_init):
    # Given
    api = api_before_init
    api.registry = None

    # When
    api.init_app(app)

    # Then
    api.load_project.assert_not_called()


def test_init_app_register_preconfigured_blueprint(app, api_before_init):
    # Given
    api = api_before_init
    api.app = MagicMock()

    # When
    api.init_app(app)

    # Then
    app.register_blueprint.assert_called_once_with(api.blueprint)
