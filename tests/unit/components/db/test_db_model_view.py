import pytest
from unittest.mock import MagicMock
from flask_sqlalchemy import SQLAlchemy
from pigal_flask.components.db import DBModelView

# ----------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_extends_sqla_model_view():
    # Given
    from flask_admin.contrib.sqla import ModelView

    # When / Then
    assert issubclass(DBModelView, ModelView)


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


@pytest.fixture(scope="module")
def db():
    # Given
    return SQLAlchemy()


@pytest.fixture(scope="module")
def model_cls(db):
    # Given
    class Person(db.Model):
        __bind_key__ = "my_demo"
        id = db.Column(db.Integer, primary_key=True)

    return Person


def test_generates_category_from_bind_key(db, model_cls):
    # When
    view = DBModelView(model_cls, db.session)

    # Then
    assert view.category == "my_demo"


# ----------------------------------------------------
#  AUTH MECHANISM
# ----------------------------------------------------


@pytest.fixture
def current_app(monkeypatch):
    # Given
    mock_app = MagicMock()
    monkeypatch.setattr("pigal_flask.components.db.current_app", mock_app)
    return mock_app


@pytest.fixture
def authentication(current_app):
    # Given
    db = MagicMock()
    db.authentication = MagicMock()
    current_app.extensions = {"db": db}
    return db.authentication


@pytest.fixture(scope="module")
def model_view(db, model_cls):
    # Given
    return DBModelView(model_cls, db.session)


def test_is_accessible_calls_get_current_user_from_authentication(
    model_view,
    authentication,
):
    # When
    model_view.is_accessible()

    # Then
    authentication.get_current_user.assert_called_with()


def test_is_accessible_calls_is_authenticated_from_authentication(
    model_view,
    authentication,
):
    # Given
    user = MagicMock()
    authentication.get_current_user.return_value = user

    # When
    model_view.is_accessible()

    # Then
    authentication.is_authenticated.assert_called_with(user)


def test_is_accessible_returns_is_authenticated_from_authentication(
    model_view,
    authentication,
):
    # When
    result = model_view.is_accessible()

    # Then
    assert result is authentication.is_authenticated.return_value


@pytest.fixture
def request_(monkeypatch):
    # Given
    mock_request = MagicMock()
    monkeypatch.setattr("pigal_flask.components.db.request", mock_request)
    return mock_request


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


def test_inaccessible_callback_redirects_to_authentication_view(
    model_view,
    redirect,
    url_for,
    request_,
):
    # When
    result = model_view.inaccessible_callback(name="any")

    # Then
    url_for.assert_called_with("db_authentication_view.login", next=request_.url)
    redirect.assert_called_with(url_for.return_value)
    assert result is redirect.return_value
