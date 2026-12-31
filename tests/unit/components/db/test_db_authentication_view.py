import pytest
from unittest.mock import MagicMock
from pigal_flask.components.db import DBAuthenticationView


# ---------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_extends_sqla_model_view():
    # Given
    from flask_admin import BaseView

    # When / Then
    assert issubclass(DBAuthenticationView, BaseView)


# ---------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


@pytest.fixture
def view():
    # Given
    return DBAuthenticationView()


def test_has_default_name(view):
    # When / Then
    assert view.name == ".."


def test_has_default_endpoint(view):
    # When / Then
    assert view.endpoint == "db_authentication_view"


def test_has_default_url(view):
    # When / Then
    assert view.url == "/admin/auth"


# ---------------------------------------------------
#  INDEX VIEW
# ----------------------------------------------------


@pytest.fixture
def app():
    # Given
    from flask import Flask

    return Flask(__name__)


@pytest.fixture
def url_for(monkeypatch):
    # Given
    mock_url_for = MagicMock()
    monkeypatch.setattr("pigal_flask.components.db.url_for", mock_url_for)
    return mock_url_for


@pytest.fixture
def redirect(monkeypatch):
    # Given
    mock_redirect = MagicMock()
    monkeypatch.setattr("pigal_flask.components.db.redirect", mock_redirect)
    return mock_redirect


@pytest.fixture
def db(app):
    # Given
    db = MagicMock()
    app.extensions["db"] = db
    return db


def test_index_redirects_to_admin_index_with_authenticated_user(
    view,
    app,
    db,
    redirect,
    url_for,
):
    # Given
    db.authentication.has_authenticated_user.return_value = True

    # When
    with app.app_context():
        html = view.index()

    # Then
    url_for.assert_called_once_with("admin.index")
    redirect.assert_called_with(url_for.return_value)
    assert redirect.return_value is html


def test_index_redirects_to_login_endpoint_with_unauthenticated_user(
    view,
    app,
    db,
    redirect,
    url_for,
):
    # Given
    db.authentication.has_authenticated_user.return_value = False

    # When
    with app.app_context():
        html = view.index()

    # Then
    url_for.assert_called_once_with("db_authentication_view.login")
    redirect.assert_called_with(url_for.return_value)
    assert redirect.return_value is html


# ---------------------------------------------------
#  LOGIN VIEW
# ----------------------------------------------------


@pytest.fixture
def request_(monkeypatch):
    # Given
    mock_request = MagicMock()
    monkeypatch.setattr("pigal_flask.components.db.request", mock_request)
    return mock_request


def test_login_renders_admin_login_html_by_default(view, app, request_):
    # Given
    view.render = MagicMock()
    request_.method = "GET"

    # When
    with app.app_context():
        html = view.login()

    # Then
    view.render.assert_called_once_with("admin/login.html")
    assert view.render.return_value is html


def test_login_redirects_to_admin_index_if_login_success(
    view,
    app,
    db,
    request_,
    redirect,
    url_for,
):
    # Given
    request_.method = "POST"
    db.authentication.login.return_value = True

    # When
    with app.app_context():
        html = view.login()

    # Then
    url_for.assert_called_once_with("admin.index")
    redirect.assert_called_with(url_for.return_value)
    assert redirect.return_value is html


@pytest.fixture
def flash(monkeypatch):
    # Given
    mock_flash = MagicMock()
    monkeypatch.setattr("pigal_flask.components.db.flash", mock_flash)
    return mock_flash


def test_login_renders_admin_login_html_if_login_fails(
    view,
    app,
    db,
    request_,
    flash,
):
    # Given
    view.render = MagicMock()
    request_.method = "POST"
    db.authentication.login.return_value = False

    # When
    with app.app_context():
        html = view.login()

    # Then
    flash.assert_called_once_with("Invalid username or password.", "danger")
    view.render.assert_called_once_with("admin/login.html")
    assert view.render.return_value is html


# ---------------------------------------------------
#  LOGOUT VIEW
# ----------------------------------------------------


def test_logout_redirects_to_admin_index(view, app, db, redirect, url_for):
    # Given
    authentication = db.authentication

    # When
    with app.app_context():
        html = view.logout()

    # Then
    authentication.logout.assert_called_once()
    url_for.assert_called_once_with("admin.index")
    redirect.assert_called_with(url_for.return_value)
    assert redirect.return_value is html
