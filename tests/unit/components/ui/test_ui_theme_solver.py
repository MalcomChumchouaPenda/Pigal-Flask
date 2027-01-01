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


def test_has_default_themes_dict(solver):
    # When / Then
    assert solver.default_themes == {}


def test_has_default_available_layouts_dict(solver):
    # When / Then
    assert solver.available_layouts == {}


# ----------------------------------------------------
#  DEFAULT THEMES LOADING
# ----------------------------------------------------


@pytest.fixture
def project_dir(tmp_path):
    # Given
    project_dir = tmp_path / "fakeproject"
    (project_dir / "themes").mkdir(parents=True)
    return project_dir


@pytest.fixture
def solver_before_load(solver, project_dir):
    # Given
    solver.project_dir = project_dir
    solver.default_themes = {}
    return solver


def test_load_default_themes_stores_defaults_json_content(
    solver_before_load, project_dir
):
    # Given
    solver = solver_before_load
    (project_dir / "themes/.defaults").write_text('{"ui":"black", "demo":"light"}')

    # When
    solver.load_default_themes()

    # Then
    assert solver.default_themes == {"ui": "black", "demo": "light"}


def test_load_default_themes_preserves_previous_themes(solver_before_load, project_dir):
    # Given
    solver = solver_before_load
    solver.default_themes["ui"] = "blue"
    (project_dir / "themes/.defaults").write_text('{"ui":"black", "demo":"light"}')

    # When
    solver.load_default_themes()

    # Then
    assert solver.default_themes == {"ui": "blue", "demo": "light"}


# ----------------------------------------------------
# APP INITIATOR
# ----------------------------------------------------


@pytest.fixture
def app():
    # Given
    app = MagicMock()
    return app


@pytest.fixture
def solver_before_init(solver):
    # Given
    solver.init_project_dir = MagicMock()
    solver.load_default_themes = MagicMock()
    solver.load_domain_modules = MagicMock(return_value=[])
    solver.find_subclasses = MagicMock(return_value=[])
    solver.find_instances = MagicMock(return_value=[])
    solver.available_layouts = {}
    solver.default_themes = {}
    return solver


def test_init_app_inits_project_dir(solver_before_init, app):
    # Given
    solver = solver_before_init

    # When
    solver.init_app(app)

    # Then
    solver.init_project_dir.assert_called_with(app)


def test_init_app_finds_solver_themes(solver_before_init, app):
    # Given
    solver = solver_before_init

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


def test_init_app_registers_solver_themes(solver_before_init, app, theme_cls):
    # Given
    solver = solver_before_init
    solver.find_subclasses.return_value = [theme_cls]

    # When
    solver.init_app(app)

    # Then
    app.register_blueprint.assert_any_call(theme_cls.return_value)


def test_init_app_registers_available_layouts(solver_before_init, app, theme_cls):
    # Given
    solver = solver_before_init
    solver.find_subclasses.return_value = [theme_cls]

    # When
    solver.init_app(app)

    # Then
    assert solver.available_layouts == {
        "any.auth": "any/auth.jinja",
        "any.public": "any/public.html",
    }


def test_init_app_loads_default_themes(solver_before_init, app):
    # Given
    solver = solver_before_init

    # When
    solver.init_app(app)

    # Then
    solver.load_default_themes.assert_called_once_with()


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
    solver.available_layouts = {
        "base.auth": "base/auth.jinja",
        "minimal.auth": "minimal/auth.html",
    }


@pytest.mark.usefixtures("before_solving")
def test_layout_uses_explicit_theme(solver):
    # When
    result = solver.layout("auth", "minimal")

    # Then
    assert result == "minimal/auth.html"


@pytest.mark.usefixtures("before_solving")
def test_layout_uses_domain_default_theme(solver, request_):
    # Given
    request_.blueprint = "demo"
    solver.default_themes = {"demo": "minimal"}

    # When
    result = solver.layout("auth")

    # Then
    assert result == "minimal/auth.html"


@pytest.mark.usefixtures("before_solving")
def test_layout_uses_project_default_theme(solver, request_):
    # Given
    request_.blueprint = "demo"
    solver.default_themes = {"ui": "minimal"}

    # When
    result = solver.layout("auth")

    # Then
    assert result == "minimal/auth.html"


@pytest.mark.usefixtures("before_solving")
def test_layout_falls_back_when_unavailable_explicit_theme(solver, request_):
    # Given
    request_.blueprint = "demo"
    solver.default_themes = {"demo": "minimal"}

    # When
    result = solver.layout("auth", "other")

    # Then
    assert result == "minimal/auth.html"


@pytest.mark.usefixtures("before_solving")
def test_layout_falls_back_when_unavailable_domain_theme(solver, request_):
    # Given
    request_.blueprint = "demo"
    solver.default_themes = {"demo": "other", "ui": "base"}

    # When
    result = solver.layout("auth")

    # Then
    assert result == "base/auth.jinja"
