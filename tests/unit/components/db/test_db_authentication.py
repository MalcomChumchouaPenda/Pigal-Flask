import pytest
from unittest.mock import MagicMock
from pigal_flask.components.db import DBAuthentication


# ---------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_extends_authentication_service_mixin():
    # Given
    from pigal_flask.mixins import AuthenticationServiceMixin

    # When / Then
    assert issubclass(DBAuthentication, AuthenticationServiceMixin)


def test_extends_project_loader_mixin():
    # Given
    from pigal_flask.mixins import ProjectLoaderMixin

    # Then
    assert issubclass(DBAuthentication, ProjectLoaderMixin)


# ---------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


@pytest.fixture
def auth():
    # Given
    return DBAuthentication()


def test_has_default_private_current_user(auth):
    # When / Then
    assert auth._current_user is None


def test_has_default_store_path(auth):
    # When / Then
    assert auth.store_path is None


# ---------------------------------------------------
#  APP INITIATORS
# ----------------------------------------------------


@pytest.fixture
def project_dir(tmp_path):
    # Given
    project_dir = tmp_path / "demo"
    project_dir.mkdir(parents=True)
    return project_dir


@pytest.fixture
def app():
    # Given
    app = MagicMock()
    app.config = {"PIGAL_DB_AUTHENTICATION_OPTIONS": {"path": "/databases/any.store"}}
    return app


@pytest.fixture
def auth_before_init(auth, project_dir):
    # Given
    side_effect = lambda app: setattr(auth, "project_dir", project_dir)
    auth.init_project_dir = MagicMock(side_effect=side_effect)
    return auth


def test_init_app_inits_project_dir(auth_before_init, app, project_dir):
    # Given
    auth = auth_before_init

    # When
    auth.init_app(app)

    # Then
    assert auth.project_dir == project_dir


def test_init_app_sets_store_path(auth_before_init, app, project_dir):
    # Given
    auth = auth_before_init

    # When
    auth.init_app(app)

    # Then
    assert auth.store_path == project_dir / "databases/any.store"


# ---------------------------------------------------
#  STORE METHODS
# ----------------------------------------------------


def test_load_store_reads_jsonified_data(auth):
    # Given
    path = MagicMock()
    path.exists.return_value = True
    path.read_text.return_value = '{"john":"doe"}'
    auth.store_path = path

    # When
    store = auth.load_store()

    # Then
    assert store == {"john": "doe"}


def test_load_store_returns_empty_dict_if_no_path(auth):
    # Given
    path = MagicMock()
    path.exists.return_value = False
    path.read_text.return_value = '{"john":"doe"}'
    auth.store_path = path

    # When
    store = auth.load_store()

    # Then
    assert store == {}


def test_load_store_returns_empty_dict_if_no_data(auth):
    # Given
    path = MagicMock()
    path.exists.return_value = True
    path.read_text.return_value = ""
    auth.store_path = path

    # When
    store = auth.load_store()

    # Then
    assert store == {}


def test_save_store_writes_jsonified_data(auth):
    # Given
    path = MagicMock()
    auth.store_path = path

    # When
    auth.save_store({"john": "doe"})

    # Then
    path.write_text.assert_called_with('{"john": "doe"}')


# ---------------------------------------------------
#  USER SERVICE METHODS
# ----------------------------------------------------


def test_create_default_user_stores_new_data(auth):
    # Given
    auth.load_store = MagicMock(return_value={"any": "any"})
    auth.save_store = MagicMock()

    # When
    auth.create_default_user("demo", "demo")

    # Then
    auth.load_store.assert_called_with()
    auth.save_store.assert_called_with({"demo": "demo", "any": "any"})


def test_delete_user_stores_updated_data(auth):
    # Given
    auth.load_store = MagicMock(return_value={"demo": "demo"})
    auth.save_store = MagicMock()

    # When
    auth.delete_user("demo")

    # Then
    auth.load_store.assert_called_with()
    auth.save_store.assert_called_with({})


@pytest.mark.parametrize("user_id, expected", [("demo", "demo"), ("any", None)])
def test_get_user_returns_stored_user_id(auth, user_id, expected):
    # Given
    auth.load_store = MagicMock(return_value={"demo": "demo"})

    # When
    result = auth.get_user(user_id)

    # Then
    assert result == expected


def test_edit_user_does_nothing(auth):
    # Given
    auth.load_store = MagicMock()
    auth.save_store = MagicMock()

    # When
    auth.edit_user("demo")

    # Then
    auth.load_store.assert_not_called()
    auth.save_store.assert_not_called()


def test_change_password_stores_updated_data(auth):
    # Given
    auth.load_store = MagicMock(return_value={"demo": "demo"})
    auth.save_store = MagicMock()

    # When
    auth.change_password("demo", "admin")

    # Then
    auth.load_store.assert_called_with()
    auth.save_store.assert_called_with({"demo": "admin"})


# ---------------------------------------------------
#  AUTHENTICATION METHODS
# ----------------------------------------------------


@pytest.mark.parametrize(
    "user_id, password, expected",
    [
        ("demo", "demo", True),
        ("demo", "admin", False),
        ("admin", "admin", False),
    ],
)
def test_login_checks_credentials(auth, user_id, password, expected):
    # Given
    auth.load_store = MagicMock(return_value={"demo": "demo"})

    # When
    credentials = dict(user_id=user_id, password=password)
    result = auth.login(credentials)

    # Then
    assert result is expected


@pytest.mark.parametrize(
    "user_id, password, expected",
    [
        ("demo", "demo", "demo"),
        ("demo", "admin", None),
        ("admin", "admin", None),
    ],
)
def test_login_updates_current_user(auth, user_id, password, expected):
    # Given
    auth.load_store = MagicMock(return_value={"demo": "demo"})

    # When
    credentials = dict(user_id=user_id, password=password)
    auth.login(credentials)

    # Then
    assert auth._current_user is expected


def test_logout_updates_current_user(auth):
    # Given
    auth._current_user = "demo"

    # When
    auth.logout()

    # Then
    assert auth._current_user is None


def test_get_current_user_returns_private_property(auth):
    # Given
    auth._current_user = object()

    # When
    user = auth.get_current_user()

    # Then
    assert user == auth._current_user


@pytest.mark.parametrize("user, expected", [("demo", True), (None, False)])
def test_is_authenticated_compares_user_with_current_user(auth, user, expected):
    # Given
    auth._current_user = user

    # When
    result = auth.is_authenticated(user)

    # Then
    assert result is expected
