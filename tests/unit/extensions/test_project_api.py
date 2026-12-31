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


def test_extends_project_loader_mixin():
    # Given
    from pigal_flask.mixins import ProjectLoaderMixin

    # Then
    assert issubclass(ProjectAPI, ProjectLoaderMixin)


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
    class_name = "pigal_flask.extensions.RBACErrorHandlerMixin"
    monkeypatch.setattr(class_name + ".init_rbac_error_handlers", MagicMock())
    monkeypatch.setattr("pigal_flask.extensions.APINamespace", FakeNamespace)
    monkeypatch.setattr("pigal_flask.extensions.APIService", FakeService)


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


def test_has_api_authentication(api):
    # Then
    assert api.authentication is None


def test_has_api_authorization(api):
    # Then
    assert api.authorization is None


def test_exposes_current_user_from_api_authentication(api):
    # Given
    api.authentication = MagicMock()

    # When
    user = api.current_user

    # Then
    assert user is api.authentication.get_current_user()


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


class FakeAuthenticationMixin:
    pass


class FakeAuthorizationMixin:
    pass


@pytest.fixture
def api_before_load(api, monkeypatch):
    # Given
    monkeypatch.setattr(
        "pigal_flask.extensions.AuthenticationServiceMixin", FakeAuthenticationMixin
    )
    monkeypatch.setattr(
        "pigal_flask.extensions.AuthorizationServiceMixin", FakeAuthorizationMixin
    )
    api.add_namespace = MagicMock()
    api.load_domain_modules = MagicMock(return_value=[])
    api.find_instances = MagicMock(return_value=[])
    api.find_subclasses = MagicMock(return_value=[])
    return api


def test_load_namespaces_finds_api_namespaces(api_before_load, app):
    # Given
    api = api_before_load

    # When
    api.load_namespaces(app)

    # Then
    api.find_instances.assert_called_with("domains.*/resources", FakeNamespace)


def test_load_namespaces_adds_api_namespaces(api_before_load, app):
    # Given
    api = api_before_load
    ns = MagicMock()
    api.find_instances.return_value = [ns]

    # When
    api.load_namespaces(app)

    # Then
    api.add_namespace.assert_any_call(ns)


def test_load_authentication_finds_project_app_authentication(api_before_load, app):
    # Given
    api = api_before_load
    pattern = "domains/auth/services"

    # When
    api.load_authentication(app)

    # Then
    api.find_subclasses.assert_called_with(pattern, FakeAuthenticationMixin)


def test_load_authentication_creates_authentication_with_found_classes(
    api_before_load, app
):
    # Given
    api = api_before_load
    authentication_cls = MagicMock()
    api.find_subclasses.return_value = [authentication_cls]

    # When
    api.load_authentication(app)

    # Then
    assert api.authentication is authentication_cls.return_value


def test_load_authorization_finds_project_app_authorization(api_before_load, app):
    # Given
    api = api_before_load
    pattern = "domains/auth/services"

    # When
    api.load_authorization(app)

    # Then
    api.find_subclasses.assert_called_with(pattern, FakeAuthorizationMixin)


def test_load_authorization_creates_authorization_with_found_classes(
    api_before_load, app
):
    # Given
    api = api_before_load
    authorization_cls = MagicMock()
    api.find_subclasses.return_value = [authorization_cls]

    # When
    api.load_authorization(app)

    # Then
    assert api.authorization is authorization_cls.return_value


# ----------------------------------------------------
#  NAMESPACE MANAGEMENT
# ----------------------------------------------------


@pytest.fixture
def api_without_namespaces(api):
    # Given
    api._rest_api = MagicMock()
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


# ----------------------------------------------------
#  APP INITIATOR
# ----------------------------------------------------


@pytest.fixture
def app():
    # Given
    app = MagicMock()
    app.jinja_env.globals = {}
    app.extensions = {}
    app.config = {
        "PIGAL_PROJECT_NAME": "demo",
        "PIGAL_PROJECT_VERSION": "0.1",
    }
    return app


@pytest.fixture
def api_before_init(api):
    # Given
    api.init_project_dir = MagicMock()
    api.load_namespaces = MagicMock()
    api.load_authentication = MagicMock()
    api.load_authorization = MagicMock()
    api._rest_api = MagicMock()
    api.blueprint = MagicMock()
    return api


def test_init_app_inits_project_dir(app, api_before_init):
    # Given
    api = api_before_init

    # When
    api.init_app(app)

    # Then
    api.init_project_dir.assert_called_with(app)


def test_init_app_updates_rest_api_title_and_version(app, api_before_init):
    # Given
    api = api_before_init

    # When
    api.init_app(app)

    # Then
    assert api._rest_api.title == "demo API"
    assert api._rest_api.version == "0.1"


def test_init_app_loads_namespaces(app, api_before_init):
    # Given
    api = api_before_init

    # When
    api.init_app(app)

    # Then
    api.load_namespaces.assert_called_once_with(app)


def test_init_app_loads_authentication(app, api_before_init):
    # Given
    api = api_before_init

    # When
    api.init_app(app)

    # Then
    api.load_authentication.assert_called_once_with(app)


def test_init_app_loads_authorization(app, api_before_init):
    # Given
    api = api_before_init

    # When
    api.init_app(app)

    # Then
    api.load_authorization.assert_called_once_with(app)


def test_init_app_registers_preconfigured_blueprint(app, api_before_init):
    # Given
    api = api_before_init

    # When
    api.init_app(app)

    # Then
    app.register_blueprint.assert_called_once_with(api.blueprint)


def test_init_app_registers_api_as_extensions(app, api_before_init):
    # Given
    api = api_before_init

    # When
    api.init_app(app)

    # Then
    assert app.extensions["api"] == api


def test_init_app_registers_api_into_jinja_env(app, api_before_init):
    # Given
    api = api_before_init

    # When
    api.init_app(app)

    # Then
    assert app.jinja_env.globals["api"] == api
