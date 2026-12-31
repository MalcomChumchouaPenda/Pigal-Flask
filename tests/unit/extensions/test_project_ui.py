import pytest
from unittest.mock import MagicMock
from pigal_flask.extensions import ProjectUI


# ----------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_extends_rbac_error_handler_mixin():
    # Given
    from pigal_flask.mixins import RBACErrorHandlerMixin

    # When / Then
    assert issubclass(ProjectUI, RBACErrorHandlerMixin)


def test_extends_config_checker_mixin():
    # Given
    from pigal_flask.mixins import ConfigCheckerMixin

    # When / Then
    assert issubclass(ProjectUI, ConfigCheckerMixin)


def test_extends_project_loader_mixin():
    # Given
    from pigal_flask.mixins import ProjectLoaderMixin

    # When / Then
    assert issubclass(ProjectUI, ProjectLoaderMixin)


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


class FakeUITheme:
    pass


@pytest.fixture
def before_instanciation(monkeypatch):
    # Given
    class_name = "pigal_flask.extensions.RBACErrorHandlerMixin"
    monkeypatch.setattr(class_name + ".init_error_handlers", MagicMock())
    monkeypatch.setattr("pigal_flask.extensions.UIBlueprint", FakeUIBlueprint)
    monkeypatch.setattr("pigal_flask.extensions.UINavigation", FakeUINavigation)
    monkeypatch.setattr("pigal_flask.extensions.UITheme", FakeUITheme)


@pytest.fixture
def ui(before_instanciation):
    # Given
    before_instanciation
    return ProjectUI()


def test_has_default_theme(ui):
    # When / Then
    assert ui.default_theme == "base"


@pytest.mark.usefixtures("before_instanciation")
def test_can_init_default_theme():
    # Given
    ui = ProjectUI(default_theme="some")

    # When / Then
    assert ui.default_theme == "some"


def test_has_available_themes(ui):
    # When / Then
    assert ui.available_themes == {}


def test_has_ui_navigation(ui):
    # When / Then
    assert isinstance(ui.navigation, FakeUINavigation)


def test_has_ui_blueprint_class(ui):
    # When / Then
    assert ui.Blueprint is FakeUIBlueprint


def test_calls_init_error_handlers(ui):
    # When / Then
    ui.init_error_handlers.assert_called_once()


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
    ui.navigation = MagicMock()
    ui.init_project_dir = MagicMock()
    ui.load_domain_modules = MagicMock(return_value=[])
    ui.find_subclasses = MagicMock(return_value=[])
    ui.find_instances = MagicMock(return_value=[])
    ui.available_themes = {}
    return ui


def test_load_project_inits_project_dir(ui_before_load, app):
    # Given
    ui = ui_before_load

    # When
    ui.load_project(app)

    # Then
    ui.init_project_dir.assert_called_with(app)


def test_load_project_finds_ui_themes(ui_before_load, app):
    # Given
    ui = ui_before_load

    # When
    ui.load_project(app)

    # Then
    ui.find_subclasses.assert_called_with("themes.*/theme", FakeUITheme)


@pytest.fixture
def theme_cls():
    # Given
    theme_cls = MagicMock()
    theme_cls.name = "any"
    theme_cls.layouts = {"auth": "auth.jinja", "public": "public.html"}
    return theme_cls


def test_load_project_registers_ui_themes(ui_before_load, app, theme_cls):
    # Given
    ui = ui_before_load
    ui.find_subclasses.return_value = [theme_cls]

    # When
    ui.load_project(app)

    # Then
    app.register_blueprint.assert_any_call(theme_cls.return_value)


def test_load_project_registers_available_themes(ui_before_load, app, theme_cls):
    # Given
    ui = ui_before_load
    ui.find_subclasses.return_value = [theme_cls]

    # When
    ui.load_project(app)

    # Then
    assert ui.available_themes == {
        ("any", "auth"): "any/auth.jinja",
        ("any", "public"): "any/public.html",
    }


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


def test_load_project_loads_navigation_files(ui_before_load, app):
    # Given
    ui = ui_before_load

    # When
    ui.load_project(app)

    # Then
    ui.load_domain_modules.assert_called_with("domains.*/navigation")


# ----------------------------------------------------
#  APP INITIATORS
# ----------------------------------------------------


@pytest.fixture
def ui_before_init(ui):
    # Given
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


def test_init_app_loads_project(app, ui_before_init):
    # Given
    ui = ui_before_init

    # When
    ui.init_app(app)

    # Then
    ui.load_project.assert_called_once_with(app)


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


# ----------------------------------------------------
#  LAYOUT SOLVING
# ----------------------------------------------------


@pytest.fixture
def request_(monkeypatch):
    # Given
    mock_request = MagicMock()
    monkeypatch.setattr("pigal_flask.extensions.request", mock_request)
    return mock_request


@pytest.fixture
def current_app(monkeypatch):
    # Given
    mock_app = MagicMock()
    monkeypatch.setattr("pigal_flask.extensions.current_app", mock_app)
    return mock_app


def test_layout_uses_explicit_theme(ui):
    # Given
    ui.available_themes = {
        ("base", "auth"): "base/auth.jinja",
        ("minimal", "auth"): "minimal/auth.html",
    }

    # When
    result = ui.layout("auth", "minimal")

    # Then
    assert result == "minimal/auth.html"


def test_layout_uses_domain_default_theme(ui, request_, current_app):
    # Given
    bp = MagicMock(default_theme="minimal")
    current_app.blueprints = {"demo": bp}
    request_.blueprint = "demo"
    ui.available_themes = {
        ("base", "auth"): "base/auth.jinja",
        ("minimal", "auth"): "minimal/auth.html",
    }

    # When
    result = ui.layout("auth")

    # Then
    assert result == "minimal/auth.html"


def test_layout_uses_project_default_theme(ui, request_, current_app):
    # Given
    bp = MagicMock(default_theme=None)
    current_app.blueprints = {"demo": bp}
    request_.blueprint = "demo"
    ui.default_theme = "minimal"
    ui.available_themes = {
        ("base", "auth"): "base/auth.jinja",
        ("minimal", "auth"): "minimal/auth.html",
    }

    # When
    result = ui.layout("auth")

    # Then
    assert result == "minimal/auth.html"


def test_layout_falls_back_when_unavailable_explicit_theme(ui, request_, current_app):
    # Given
    bp = MagicMock(default_theme="minimal")
    current_app.blueprints = {"demo": bp}
    request_.blueprint = "demo"
    ui.available_themes = {
        ("base", "auth"): "base/auth.jinja",
        ("minimal", "auth"): "minimal/auth.html",
    }

    # When
    result = ui.layout("auth", "other")

    # Then
    assert result == "minimal/auth.html"


def test_layout_falls_back_when_unavailable_domain_theme(ui, request_, current_app):
    # Given
    ui.available_themes = ["base"]
    bp = MagicMock(default_theme="other")
    current_app.blueprints = {"demo": bp}
    request_.blueprint = "demo"
    ui.default_theme = "base"
    ui.available_themes = {("base", "auth"): "base/auth.jinja"}

    # When
    result = ui.layout("auth")

    # Then
    assert result == "base/auth.jinja"
