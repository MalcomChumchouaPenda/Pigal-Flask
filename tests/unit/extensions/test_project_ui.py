from unittest.mock import MagicMock
import pytest
from flask import Blueprint
from pigal_flask.extensions import ProjectUI
from pigal_flask.utils import ProjectLoaderMixin


def test_uses_project_loader_mixin():
    assert issubclass(ProjectUI, ProjectLoaderMixin)


@pytest.fixture
def ui():
    # Given
    return ProjectUI()


@pytest.fixture
def app():
    # Given
    app = MagicMock()
    app.config = {
        "PIGAL_PROJECT_NAME": "demo",
        "PIGAL_PROJECT_VERSION": "0.1",
    }
    return app


def test_register_pages_registers_blueprint(app, ui):
    # Given
    demo_pages = MagicMock(bp=Blueprint("demo", "test.demo"))
    registry = MagicMock(pages={"demo": demo_pages})

    # When
    ui._register_pages(app, registry)

    # Then
    app.register_blueprint.assert_any_call(demo_pages.bp, url_prefix="/demo")


def test_register_pages_configures_blueprint(app, ui):
    # Given
    demo_pages = MagicMock(bp=Blueprint("demo", "test.demo"))
    registry = MagicMock(pages={"demo": demo_pages})

    # When
    ui._register_pages(app, registry)

    # Then
    assert demo_pages.bp.template_folder == "./templates"


def test_register_pages_registers_home_with_no_prefix(app, ui):
    # Given
    home_pages = MagicMock(bp=Blueprint("home", "test.home"))
    registry = MagicMock(pages={"home": home_pages})

    # When
    ui._register_pages(app, registry)

    # Then
    app.register_blueprint.assert_any_call(home_pages.bp, url_prefix="/")


@pytest.fixture
def ui_before_init(ui):
    # Given
    ui.load_project = MagicMock()
    ui._register_pages = MagicMock()
    return ui


def test_init_app_load_project(app, ui_before_init):
    # Given
    ui = ui_before_init

    # When
    ui.init_app(app)

    # Then
    ui.load_project.assert_called_once_with(app)


def test_init_app_registers_pages(app, ui_before_init):
    # Given
    registry = MagicMock()
    ui = ui_before_init
    ui.load_project.return_value = registry

    # When
    ui.init_app(app)

    # Then
    ui._register_pages.assert_called_once_with(app, registry)
