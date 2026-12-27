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
#  APP INITIATORS
# ----------------------------------------------------


@pytest.fixture
def app():
    # Given
    app = MagicMock()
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
def test_init_app_registers_extension(rbac, app):
    # When
    rbac.init_app(app)

    # Then
    assert app.extensions["rbac"] == rbac
