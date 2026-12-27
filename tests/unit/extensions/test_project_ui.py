import pytest
from unittest.mock import MagicMock
from pigal_flask.extensions import ProjectUI


# ----------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_extends_rbac_error_handler_mixin():
    # Given
    from pigal_flask.mixins import RBACErrorHandlerMixin

    # Then
    assert issubclass(ProjectUI, RBACErrorHandlerMixin)


def test_is_config_checker_mixin():
    # Given
    from pigal_flask.mixins import ConfigCheckerMixin

    # Then
    assert issubclass(ProjectUI, ConfigCheckerMixin)


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


def test_has_required_config():
    # Given / When / Then
    assert ProjectUI.required_config == (
        "PIGAL_PROJECT_NAME",
        "PIGAL_PROJECT_VERSION",
    )


class FakeUIBlueprint:
    pass


class FakeUINavigation:
    pass


class FakeDBAdmin:
    pass


@pytest.fixture
def before_instanciation(monkeypatch):
    # Given
    init_method_name = "init_rbac_error_handlers"
    mixin_name = "pigal_flask.extensions.RBACErrorHandlerMixin"
    monkeypatch.setattr(f"{mixin_name}.{init_method_name}", MagicMock())
    monkeypatch.setattr("pigal_flask.extensions.UIBlueprint", FakeUIBlueprint)
    monkeypatch.setattr("pigal_flask.extensions.UINavigation", FakeUINavigation)
    monkeypatch.setattr("pigal_flask.extensions.DBAdmin", FakeDBAdmin)


@pytest.mark.usefixtures("before_instanciation")
def test_can_be_instantiated_with_registry():
    # Given
    registry = MagicMock()

    # When
    ui = ProjectUI(registry=registry)

    # Then
    assert ui.registry is registry


@pytest.fixture
def ui(before_instanciation):
    # Given
    before_instanciation
    return ProjectUI()


def test_has_db_admin(ui):
    # Then
    assert isinstance(ui.admin, FakeDBAdmin)


def test_has_ui_navigation(ui):
    # Then
    assert isinstance(ui.navigation, FakeUINavigation)


def test_has_ui_blueprint_class(ui):
    # Then
    assert ui.Blueprint is FakeUIBlueprint


def test_calls_init_rbac_error_handlers(ui):
    # Then
    ui.init_rbac_error_handlers.assert_called_once()


# ----------------------------------------------------
#  MENU CREATION
# ----------------------------------------------------


def test_add_menu_uses_ui_navigation(ui):
    # Given
    nav = MagicMock()
    ui.navigation = nav

    # When
    ui.add_menu("sidebar", label="Demo")
    ui.add_menu("users", to="sidebar", label="Users")

    # Then
    nav.add_menu.assert_any_call("sidebar", to=None, label="Demo")
    nav.add_menu.assert_any_call("users", to="sidebar", label="Users")


def test_add_link_uses_ui_navigation(ui):
    # Given
    nav = MagicMock()
    ui.navigation = nav

    # When
    ui.add_link("n1", to="bar", label="N1", endpoint="n1")
    ui.add_link("n2", to="bar", label="N2", url="/n2")

    # Then
    nav.add_link.assert_any_call("n1", to="bar", label="N1", endpoint="n1", url=None)
    nav.add_link.assert_any_call("n2", to="bar", label="N2", endpoint=None, url="/n2")


def test_add_admin_view_uses_db_admin(ui):
    # Given
    view = MagicMock()
    admin = MagicMock()
    ui.admin = admin

    # When
    ui.add_admin_view(view)

    # Then
    admin.add_view.assert_called_with(view)


# ----------------------------------------------------
#  PROJECT LOADING
# ----------------------------------------------------


@pytest.fixture
def app():
    # Given
    app = MagicMock()
    app.jinja_env.globals = {}
    app.config = {
        "PIGAL_PROJECT_NAME": "demo",
        "PIGAL_PROJECT_VERSION": "0.1",
    }
    return app


@pytest.fixture
def registry():
    # Given
    registry = MagicMock()
    registry.load_modules.return_value = []
    registry.find_instances.return_value = []
    return registry


class FakeRBACMixin:
    pass


@pytest.fixture
def ui_before_load(ui, monkeypatch):
    # Given
    monkeypatch.setattr("pigal_flask.extensions.RBACMixin", FakeRBACMixin)
    ui.rbac = None
    ui.navigation = MagicMock()
    return ui


def test_load_project_finds_project_rbac(ui_before_load, app, registry):
    # Given
    ui = ui_before_load

    # When
    ui.load_project(app, registry)

    # Then
    registry.find_subclasses.assert_called_with("modules/auth/services", FakeRBACMixin)


def test_load_project_creates_rbac_with_found_classes(ui_before_load, app, registry):
    # Given
    ui = ui_before_load
    rbac_cls = MagicMock()
    registry.find_subclasses.return_value = [rbac_cls]

    # When
    ui.load_project(app, registry)

    # Then
    assert ui.rbac is rbac_cls.return_value


def test_load_project_finds_ui_blueprints(ui_before_load, app, registry):
    # Given
    ui = ui_before_load

    # When
    ui.load_project(app, registry)

    # Then
    registry.find_instances.assert_called_with("modules.*/pages", FakeUIBlueprint)


def test_load_project_registers_ui_blueprints(ui_before_load, app, registry):
    # Given
    ui = ui_before_load
    bp = MagicMock()
    registry.find_instances.return_value = [bp]

    # When
    ui.load_project(app, registry)

    # Then
    app.register_blueprint.assert_any_call(bp)


def test_load_project_sets_ui_blueprints_rbac(ui_before_load, app, registry):
    # Given
    ui = ui_before_load
    bp = MagicMock()
    rbac_cls = MagicMock()
    registry.find_subclasses.return_value = [rbac_cls]
    registry.find_instances.return_value = [bp]

    # When
    ui.load_project(app, registry)

    # Then
    assert bp.rbac is ui.rbac
    assert bp.rbac_error_handler is ui


def test_load_project_loads_navigation_files(ui_before_load, app, registry):
    # Given
    ui = ui_before_load

    # When
    ui.load_project(app, registry)

    # Then
    registry.load_modules.assert_called_with("modules.*/navigation")


def test_load_project_sets_ui_navigation_rbac(ui_before_load, app, registry):
    # Given
    ui = ui_before_load
    nav = ui.navigation
    rbac_cls = MagicMock()
    registry.find_subclasses.return_value = [rbac_cls]

    # When
    ui.load_project(app, registry)

    # Then
    assert nav.rbac is ui.rbac


# ----------------------------------------------------
#  APP INITIATORS
# ----------------------------------------------------


@pytest.fixture
def ui_before_init(ui):
    # Given
    ui.rbac = MagicMock()
    ui.admin = MagicMock()
    ui.navigation = MagicMock()
    ui.load_project = MagicMock()
    ui.check_config = MagicMock()
    return ui


def test_init_app_checks_app_config(app, ui_before_init):
    # Given
    ui = ui_before_init

    # When
    ui.init_app(app)

    # Then
    ui.check_config.assert_called_once_with(app.config)


def test_init_app_loads_project_if_registry(app, ui_before_init):
    # Given
    ui = ui_before_init
    ui.registry = MagicMock()

    # When
    ui.init_app(app)

    # Then
    ui.load_project.assert_called_once_with(app, ui.registry)


def test_init_app_doesnt_load_project_if_no_registry(app, ui_before_init):
    # Given
    ui = ui_before_init
    ui.registry = None

    # When
    ui.init_app(app)

    # Then
    ui.load_project.assert_not_called()


def test_init_app_calls_db_admin(app, ui_before_init):
    # Given
    ui = ui_before_init

    # When
    ui.init_app(app)

    # Then
    ui.admin.init_app.assert_called_once_with(app)


def test_init_app_builds_ui_navigation(app, ui_before_init):
    # Given
    ui = ui_before_init
    nav = ui.navigation

    # When
    ui.init_app(app)

    # Then
    nav.build_navigation.assert_called_once()


def test_init_app_builds_ui_navigation_menus(app, ui_before_init):
    # Given
    ui = ui_before_init
    nav = ui.navigation

    # When
    ui.init_app(app)

    # Then
    nav.build_menus.assert_called_once()


def test_init_app_registers_ui_navigation_menus_into_jinja_env(app, ui_before_init):
    # Given
    ui = ui_before_init
    nav = ui.navigation

    # When
    ui.init_app(app)

    # Then
    assert app.jinja_env.globals["menus"] == nav.menus
