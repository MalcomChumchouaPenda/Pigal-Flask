import pytest
from unittest.mock import MagicMock
from pigal_flask.components import DBLoginView


def test_extends_sqla_model_view():
    # Given
    from flask_admin import BaseView

    # When / Then
    assert issubclass(DBLoginView, BaseView)


@pytest.fixture
def view():
    # Given
    return DBLoginView()


def test_has_default_name(view):
    # When / Then
    assert view.name == "Data Login"


def test_has_default_endpoint(view):
    # When / Then
    assert view.endpoint == "db.login"


@pytest.fixture
def app():
    # Given
    from flask import Flask

    return Flask(__name__)


def test_index_render_admin_login_html(view, app):
    # Given
    view.render = MagicMock()

    # When
    with app.app_context():
        html = view.index()

    # Then
    view.render.assert_called_once_with("admin/login.html")
    assert view.render.return_value is html
