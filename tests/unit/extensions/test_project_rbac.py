import pytest
from unittest.mock import MagicMock
from pigal_flask.extensions import ProjectRBAC


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


def test_cannot_be_instantiated_without_registry():
    # Given / When / Then
    with pytest.raises(TypeError, match="registry"):
        ProjectRBAC()


@pytest.fixture
def registry():
    # Given
    return MagicMock(project_dir="C:/demo")


@pytest.fixture
def rbac(registry):
    # Given
    return ProjectRBAC(registry)


def test_has_registry(rbac, registry):
    # When / Then
    assert rbac.registry is registry


def test_has_service(rbac):
    # When / Then
    assert rbac.service is None


# ----------------------------------------------------
#  PROXIED METHODS
# ----------------------------------------------------


@pytest.fixture
def configured_rbac(rbac):
    # Given
    rbac.service = MagicMock()
    return rbac


def test_get_current_user_calls_service_method(configured_rbac):
    # Given
    rbac = configured_rbac
    service = rbac.service

    # When
    user = rbac.get_current_user()

    # Then
    service.get_current_user.assert_called_once_with()
    assert service.get_current_user.return_value == user


def test_is_authenticated_calls_service_method(configured_rbac):
    # Given
    rbac = configured_rbac
    service = rbac.service
    user = MagicMock()

    # When
    result = rbac.is_authenticated(user)

    # Then
    service.is_authenticated.assert_called_once_with(user)
    assert service.is_authenticated.return_value == result


def test_has_roles_calls_service_method(configured_rbac):
    # Given
    rbac = configured_rbac
    service = rbac.service
    user = MagicMock()

    # When
    result = rbac.has_roles(user, "x", "y")

    # Then
    service.has_roles.assert_called_once_with(user, "x", "y")
    assert service.has_roles.return_value == result


def test_has_permissions_calls_service_method(configured_rbac):
    # Given
    rbac = configured_rbac
    service = rbac.service
    user = MagicMock()

    # When
    result = rbac.has_permissions(user, "x", "y")

    # Then
    service.has_permissions.assert_called_once_with(user, "x", "y")
    assert service.has_permissions.return_value == result


# ----------------------------------------------------
#  APP INITIATORS
# ----------------------------------------------------


@pytest.fixture
def app():
    # Given
    app = MagicMock()
    app.jinja_env.globals = {}
    app.extensions = {}
    return app


@pytest.fixture
def registry():
    # Given
    registry = MagicMock()
    registry.load_modules.return_value = []
    registry.find_instances.return_value = []
    return registry


class FakeMixin:
    pass


@pytest.fixture
def before_init(monkeypatch):
    # Given
    monkeypatch.setattr("pigal_flask.extensions.RBACServiceMixin", FakeMixin)


@pytest.mark.usefixtures("before_init")
def test_init_app_finds_project_rbac_service(rbac, app, registry):
    # When
    rbac.init_app(app)

    # Then
    registry.find_subclasses.assert_called_with("modules/auth/services", FakeMixin)


@pytest.mark.usefixtures("before_init")
def test_init_app_creates_service_with_found_classes(rbac, app, registry):
    # Given
    rbac_service_cls = MagicMock()
    registry.find_subclasses.return_value = [rbac_service_cls]

    # When
    rbac.init_app(app)

    # Then
    assert rbac.service is rbac_service_cls.return_value


@pytest.mark.usefixtures("before_init")
def test_init_app_registers_rbac_as_extension(rbac, app):
    # When
    rbac.init_app(app)

    # Then
    assert app.extensions["rbac"] == rbac


@pytest.mark.usefixtures("before_init")
def test_init_app_registers_db_into_jinja_env(rbac, app):
    # When
    rbac.init_app(app)

    # Then
    assert app.jinja_env.globals["rbac"] == rbac
