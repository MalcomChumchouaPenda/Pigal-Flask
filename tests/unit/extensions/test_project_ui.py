import pytest
from unittest.mock import MagicMock
from pigal_flask.extensions import ProjectUI


# ----------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_extends_http_error_handler_mixin():
    # Given
    from pigal_flask.mixins import HTTPErrorHandlerMixin

    # When / Then
    assert issubclass(ProjectUI, HTTPErrorHandlerMixin)


def test_extends_rbac_error_handler_mixin():
    # Given
    from pigal_flask.mixins import RBACErrorHandlerMixin

    # When / Then
    assert issubclass(ProjectUI, RBACErrorHandlerMixin)


def test_extends_config_checker_mixin():
    # Given
    from pigal_flask.mixins import ProjectCheckerMixin

    # When / Then
    assert issubclass(ProjectUI, ProjectCheckerMixin)


def test_extends_project_loader_mixin():
    # Given
    from pigal_flask.mixins import ProjectLoaderMixin

    # When / Then
    assert issubclass(ProjectUI, ProjectLoaderMixin)


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


class FakeUIBlueprint:
    pass


class FakeUINavigation:
    pass


class FakeUIThemeSolver:
    def __init__(self, *args, **kwargs):
        self.args = args
        self.kwargs = kwargs
        self.default_themes = {}


@pytest.fixture
def before_instanciation(monkeypatch):
    # Given
    http_mixin_name = "pigal_flask.extensions.HTTPErrorHandlerMixin"
    rbac_mixin_name = "pigal_flask.extensions.RBACErrorHandlerMixin"
    monkeypatch.setattr(http_mixin_name + ".init_http_error_handlers", MagicMock())
    monkeypatch.setattr(rbac_mixin_name + ".init_rbac_error_handlers", MagicMock())
    monkeypatch.setattr("pigal_flask.extensions.UIBlueprint", FakeUIBlueprint)
    monkeypatch.setattr("pigal_flask.extensions.UINavigation", FakeUINavigation)
    monkeypatch.setattr("pigal_flask.extensions.UIThemeSolver", FakeUIThemeSolver)


@pytest.fixture
def ui(before_instanciation):
    # Given
    before_instanciation
    return ProjectUI()


def test_has_ui_navigation(ui):
    # When / Then
    assert isinstance(ui.navigation, FakeUINavigation)


def test_has_ui_blueprint_class(ui):
    # When / Then
    assert ui.Blueprint is FakeUIBlueprint


def test_has_ui_theme_solver(ui):
    # When / Then
    assert isinstance(ui.theme_solver, FakeUIThemeSolver)


def test_has_default_theme_not_linked_to_theme_solver(ui):
    # When / Then
    assert ui.default_theme == None
    assert "ui" not in ui.theme_solver.default_themes


@pytest.mark.usefixtures("before_instanciation")
def test_can_set_default_theme_linked_to_theme_solver(ui):
    # Given
    ui = ProjectUI(default_theme="some")

    # When / Then
    assert ui.default_theme == "some"
    assert ui.default_theme == ui.theme_solver.default_themes["ui"]


def test_calls_init_rbac_error_handlers(ui):
    # When / Then
    ui.init_rbac_error_handlers.assert_called_once()


def test_calls_init_http_error_handlers(ui):
    # When / Then
    ui.init_http_error_handlers.assert_called_once()


# ----------------------------------------------------
#  MENU ACCESS
# ----------------------------------------------------


def test_visible_menus_calls_navigation(ui):
    # Given
    nav = MagicMock()
    ui.navigation = nav

    # When
    result = ui.visible_menus("any")

    # Then
    nav.visible_menus.assert_called_with("any")
    assert nav.visible_menus.return_value is result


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


# ----------------------------------------------------
#  LAYOUT SOLVING
# ----------------------------------------------------


def test_layout_calls_ui_theme_solver_method(ui):
    # Given
    solver = MagicMock()
    ui.theme_solver = solver

    # When
    ui.layout("auth", theme="minimal")

    # Then
    solver.layout.assert_called_with("auth", theme="minimal")


def test_layout_returns_ui_theme_solver_methode(ui):
    # Given
    solver = MagicMock()
    ui.theme_solver = solver

    # When
    result = ui.layout("auth", theme="minimal")

    # Then
    assert result == solver.layout.return_value


# ----------------------------------------------------
#  PROJECT LOADING
# ----------------------------------------------------


@pytest.fixture
def app():
    # Given
    app = MagicMock()
    app.extensions = {}
    app.jinja_env.globals = {}
    app.config = {
        "PIGAL_PROJECT_NAME": "demo",
        "PIGAL_PROJECT_VERSION": "0.1",
    }
    return app


@pytest.fixture
def ui_before_load(ui):
    # Given
    ui.theme_solver = MagicMock(default_themes={})
    ui.init_project_dir = MagicMock()
    ui.load_domain_modules = MagicMock(return_value=[])
    ui.find_subclasses = MagicMock(return_value=[])
    ui.find_instances = MagicMock(return_value=[])
    return ui


def test_load_project_inits_project_dir(ui_before_load, app):
    # Given
    ui = ui_before_load

    # When
    ui.load_project(app)

    # Then
    ui.init_project_dir.assert_called_with(app)


def test_load_project_finds_ui_blueprints(ui_before_load, app):
    # Given
    ui = ui_before_load

    # When
    ui.load_project(app)

    # Then
    ui.find_instances.assert_called_with("domains.*/pages", FakeUIBlueprint)


def test_load_project_registers_ui_blueprints(ui_before_load, app):
    # Given
    ui = ui_before_load
    bp = MagicMock()
    ui.find_instances.return_value = [bp]

    # When
    ui.load_project(app)

    # Then
    app.register_blueprint.assert_any_call(bp)


def test_load_project_registers_ui_blueprints_default_theme(ui_before_load, app):
    # Given
    ui = ui_before_load
    bp = MagicMock()
    bp.default_theme = "any"
    ui.find_instances.return_value = [bp]
    solver = ui.theme_solver

    # When
    ui.load_project(app)

    # Then
    assert solver.default_themes[bp.name] == "any"


def test_load_project_ignores_ui_blueprints_empty_default_theme(ui_before_load, app):
    # Given
    ui = ui_before_load
    bp = MagicMock()
    bp.default_theme = None
    ui.find_instances.return_value = [bp]
    solver = ui.theme_solver

    # When
    ui.load_project(app)

    # Then
    assert not bp.name in solver.default_themes


# ----------------------------------------------------
#  APP INITIATORS
# ----------------------------------------------------


@pytest.fixture
def ui_before_init(ui):
    # Given
    ui.navigation = MagicMock()
    ui.theme_solver = MagicMock()
    ui.load_project = MagicMock()
    ui.assert_config_exists = MagicMock()
    ui.register_http_error_handlers = MagicMock()
    return ui


def test_init_app_checks_app_config(app, ui_before_init):
    # Given
    ui = ui_before_init
    required = (
        "PIGAL_PROJECT_NAME",
        "PIGAL_PROJECT_VERSION",
    )

    # When
    ui.init_app(app)

    # Then
    ui.assert_config_exists.assert_called_once_with(app, required)


def test_init_app_loads_project(app, ui_before_init):
    # Given
    ui = ui_before_init

    # When
    ui.init_app(app)

    # Then
    ui.load_project.assert_called_once_with(app)


def test_init_app_calls_theme_solver_init_app(app, ui_before_init):
    # Given
    ui = ui_before_init
    solver = ui.theme_solver

    # When
    ui.init_app(app)

    # Then
    solver.init_app.assert_called_with(app)


def test_init_app_calls_navigation_init_app(app, ui_before_init):
    # Given
    ui = ui_before_init
    nav = ui.navigation

    # When
    ui.init_app(app)

    # Then
    nav.init_app.assert_called_with(app)


def test_init_app_registers_http_error_handlers(app, ui_before_init):
    # Given
    ui = ui_before_init

    # When
    ui.init_app(app)

    # Then
    ui.register_http_error_handlers.assert_called_with(app)


def test_init_app_registers_ui_into_jinja_env(app, ui_before_init):
    # Given
    ui = ui_before_init

    # When
    ui.init_app(app)

    # Then
    assert app.jinja_env.globals["ui"] == ui


def test_init_app_registers_ui_as_extension(app, ui_before_init):
    # Given
    ui = ui_before_init

    # When
    ui.init_app(app)

    # Then
    assert app.extensions["ui"] == ui
