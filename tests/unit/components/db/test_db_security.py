import pytest
from unittest.mock import MagicMock
from pigal_flask.components.db import DBSecurity


# ---------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_extends_db_security_mixin():
    # Given
    from pigal_flask.mixins import DBSecurityMixin

    # When / Then
    assert issubclass(DBSecurity, DBSecurityMixin)


# ---------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


@pytest.fixture
def security():
    # Given
    return DBSecurity()


def test_has_default_private_current_user(security):
    # When / Then
    assert security._current_user is None


def test_has_default_private_path(security):
    # When / Then
    assert security._path is None


def test_has_default_private_fernet(security):
    # When / Then
    assert security._fernet is None


# ---------------------------------------------------
#  STORE METHODS
# ----------------------------------------------------


def test_init_store_sets_path(security):
    # Given
    from pathlib import Path

    # When
    security.init_store(".dbstore", "my-key")

    # Then
    assert isinstance(security._path, Path)


def test_init_store_sets_fernet_with_key(security):
    # Given
    from cryptography.fernet import Fernet

    # When
    security.init_store(".dbstore", "my-key")

    # Then
    assert isinstance(security._fernet, Fernet)


@pytest.fixture
def configured_security(security):
    # Given
    security._path = MagicMock()
    security._fernet = MagicMock()
    return security


@pytest.fixture
def json(monkeypatch):
    # Given
    mock_json = MagicMock()
    monkeypatch.setattr("pigal_flask.components.db.json", mock_json)
    return mock_json


def test_load_store_returns_decrypted_data(configured_security, json):
    # Given
    security = configured_security
    fernet = security._fernet
    path = security._path

    # When
    store = security.load_store()

    # Then
    fernet.decrypt.assert_called_with(path.read_bytes.return_value)
    json.loads.assert_called_with(fernet.decrypt.return_value)
    assert store is json.loads.return_value


def test_load_store_returns_empty_dict_if_no_path(configured_security):
    # Given
    security = configured_security
    path = security._path
    path.exists.return_value = False

    # When
    store = security.load_store()

    # Then
    assert store == {}


def test_save_store_returns_decrypted_data(configured_security):
    # Given
    security = configured_security
    fernet = security._fernet
    path = security._path
    store = {"x": 1}

    # When
    security.save_store(store)

    # Then
    path.write_bytes.assert_called_with(fernet.encrypt.return_value)


# ---------------------------------------------------
#  AUTH METHODS
# ----------------------------------------------------


def test_get_current_user_returns_private_property(security):
    # Given
    security._current_user = object()

    # When
    user = security.get_current_user()

    # Then
    assert user == security._current_user


def test_create_user_stores_credentials(security):
    # Given
    security.load_store = MagicMock(return_value={"any": "any"})
    security.save_store = MagicMock()

    # When
    security.create_user("demo", "demo")

    # Then
    security.load_store.assert_called_with()
    security.save_store.assert_called_with({"demo": "demo", "any": "any"})


@pytest.mark.parametrize(
    "identifier, password, expected",
    [
        ("demo", "demo", True),
        ("demo", "admin", False),
        ("admin", "admin", False),
    ],
)
def test_login_checks_credentials(security, identifier, password, expected):
    # Given
    security.load_store = MagicMock(return_value={"demo": "demo"})

    # When
    result = security.login(identifier, password)

    # Then
    assert result is expected


@pytest.mark.parametrize(
    "identifier, password, expected",
    [
        ("demo", "demo", "demo"),
        ("demo", "admin", None),
        ("admin", "admin", None),
    ],
)
def test_login_updates_current_user(security, identifier, password, expected):
    # Given
    security.load_store = MagicMock(return_value={"demo": "demo"})

    # When
    security.login(identifier, password)

    # Then
    assert security._current_user is expected


def test_logout_updates_current_user(security):
    # Given
    security._current_user = "demo"

    # When
    security.logout()

    # Then
    assert security._current_user is None


@pytest.mark.parametrize("user, expected", [("demo", True), (None, False)])
def test_is_authenticated_compares_user_with_current_user(security, user, expected):
    # Given
    security._current_user = user

    # When
    result = security.is_authenticated(user)

    # Then
    assert result is expected


@pytest.mark.parametrize("user, expected", [("demo", True), (None, False)])
def test_has_authenticated_user_checks_with_current_user(security, user, expected):
    # Given
    security._current_user = user

    # When
    result = security.has_authenticated_user()

    # Then
    assert result is expected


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


def test_on_unauthenticated_redirects_to_login_view(
    security,
    redirect,
    url_for,
    request_,
):
    # When
    result = security.on_unauthenticated()

    # Then
    url_for.assert_called_with("db_security_view.index", next=request_.url)
    redirect.assert_called_with(url_for.return_value)
    assert result is redirect.return_value
