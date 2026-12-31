import pytest
from unittest.mock import MagicMock
from pigal_flask.components.ui import UIThemeSolver


# ----------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_extends_project_loader_mixin():
    # Given
    from pigal_flask.mixins import ProjectLoaderMixin

    # When / Then
    assert issubclass(UIThemeSolver, ProjectLoaderMixin)


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


class FakeUITheme:
    pass


@pytest.fixture
def before_instanciation(monkeypatch):
    # Given
    monkeypatch.setattr("pigal_flask.components.ui.UITheme", FakeUITheme)


@pytest.fixture
def solver(before_instanciation):
    # Given
    before_instanciation
    return UIThemeSolver()


def test_has_default_theme(solver):
    # When / Then
    assert solver.default_theme == "base"


@pytest.mark.usefixtures("before_instanciation")
def test_can_init_default_theme():
    # Given
    solver = UIThemeSolver(default_theme="some")

    # When / Then
    assert solver.default_theme == "some"


def test_has_available_themes(solver):
    # When / Then
    assert solver.available_themes == {}


# ----------------------------------------------------
# APP INITIATOR
# ----------------------------------------------------


@pytest.fixture
def app():
    # Given
    app = MagicMock()
    return app


@pytest.fixture
def solver_before_load(solver):
    # Given
    solver.init_project_dir = MagicMock()
    solver.load_domain_modules = MagicMock(return_value=[])
    solver.find_subclasses = MagicMock(return_value=[])
    solver.find_instances = MagicMock(return_value=[])
    solver.available_themes = {}
    return solver


def test_init_app_inits_project_dir(solver_before_load, app):
    # Given
    solver = solver_before_load

    # When
    solver.init_app(app)

    # Then
    solver.init_project_dir.assert_called_with(app)


def test_init_app_finds_solver_themes(solver_before_load, app):
    # Given
    solver = solver_before_load

    # When
    solver.init_app(app)

    # Then
    solver.find_subclasses.assert_called_with("themes.*/theme", FakeUITheme)


@pytest.fixture
def theme_cls():
    # Given
    theme_cls = MagicMock()
    theme_cls.name = "any"
    theme_cls.layouts = {"auth": "auth.jinja", "public": "public.html"}
    return theme_cls


def test_init_app_registers_solver_themes(solver_before_load, app, theme_cls):
    # Given
    solver = solver_before_load
    solver.find_subclasses.return_value = [theme_cls]

    # When
    solver.init_app(app)

    # Then
    app.register_blueprint.assert_any_call(theme_cls.return_value)


def test_init_app_registers_available_themes(solver_before_load, app, theme_cls):
    # Given
    solver = solver_before_load
    solver.find_subclasses.return_value = [theme_cls]

    # When
    solver.init_app(app)

    # Then
    assert solver.available_themes == {
        ("any", "auth"): "any/auth.jinja",
        ("any", "public"): "any/public.html",
    }


# ----------------------------------------------------
#  LAYOUT SOLVING
# ----------------------------------------------------


@pytest.fixture
def request_(monkeypatch):
    # Given
    mock_request = MagicMock()
    monkeypatch.setattr("pigal_flask.components.ui.request", mock_request)
    return mock_request


@pytest.fixture
def current_app(monkeypatch):
    # Given
    mock_app = MagicMock()
    monkeypatch.setattr("pigal_flask.components.ui.current_app", mock_app)
    return mock_app


@pytest.fixture
def before_solving(solver):
    # Given
    solver.available_themes = {
        ("base", "auth"): "base/auth.jinja",
        ("minimal", "auth"): "minimal/auth.html",
    }


@pytest.mark.usefixtures("before_solving")
def test_layout_uses_explicit_theme(solver):
    # When
    result = solver.layout("auth", "minimal")

    # Then
    assert result == "minimal/auth.html"


@pytest.mark.usefixtures("before_solving")
def test_layout_uses_domain_default_theme(solver, request_, current_app):
    # Given
    bp = MagicMock(default_theme="minimal")
    current_app.blueprints = {"demo": bp}
    request_.blueprint = "demo"

    # When
    result = solver.layout("auth")

    # Then
    assert result == "minimal/auth.html"


@pytest.mark.usefixtures("before_solving")
def test_layout_uses_project_default_theme(solver, request_, current_app):
    # Given
    bp = MagicMock(default_theme=None)
    current_app.blueprints = {"demo": bp}
    request_.blueprint = "demo"
    solver.default_theme = "minimal"

    # When
    result = solver.layout("auth")

    # Then
    assert result == "minimal/auth.html"


@pytest.mark.usefixtures("before_solving")
def test_layout_falls_back_when_unavailable_explicit_theme(
    solver,
    request_,
    current_app,
):
    # Given
    bp = MagicMock(default_theme="minimal")
    current_app.blueprints = {"demo": bp}
    request_.blueprint = "demo"

    # When
    result = solver.layout("auth", "other")

    # Then
    assert result == "minimal/auth.html"


@pytest.mark.usefixtures("before_solving")
def test_layout_falls_back_when_unavailable_domain_theme(
    solver,
    request_,
    current_app,
):
    # Given
    bp = MagicMock(default_theme="other")
    current_app.blueprints = {"demo": bp}
    request_.blueprint = "demo"
    solver.default_theme = "base"

    # When
    result = solver.layout("auth")

    # Then
    assert result == "base/auth.jinja"
