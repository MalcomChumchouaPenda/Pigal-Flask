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
def security():
    # Given
    return DBAuthentication()


def test_has_default_private_current_user(security):
    # When / Then
    assert security._current_user is None


def test_has_default_store_path(security):
    # When / Then
    assert security.store_path is None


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
def security_before_init(security, project_dir):
    # Given
    side_effect = lambda app: setattr(security, "project_dir", project_dir)
    security.init_project_dir = MagicMock(side_effect=side_effect)
    return security


def test_init_app_inits_project_dir(security_before_init, app, project_dir):
    # Given
    security = security_before_init

    # When
    security.init_app(app)

    # Then
    assert security.project_dir == project_dir


def test_init_app_sets_store_path(security_before_init, app, project_dir):
    # Given
    security = security_before_init

    # When
    security.init_app(app)

    # Then
    assert security.store_path == project_dir / "databases/any.store"


# ---------------------------------------------------
#  STORE METHODS
# ----------------------------------------------------


def test_load_store_reads_jsonified_data(security):
    # Given
    path = MagicMock()
    path.exists.return_value = True
    path.read_text.return_value = '{"john":"doe"}'
    security.store_path = path

    # When
    store = security.load_store()

    # Then
    assert store == {"john": "doe"}


def test_load_store_returns_empty_dict_if_no_path(security):
    # Given
    path = MagicMock()
    path.exists.return_value = False
    path.read_text.return_value = '{"john":"doe"}'
    security.store_path = path

    # When
    store = security.load_store()

    # Then
    assert store == {}


def test_load_store_returns_empty_dict_if_no_data(security):
    # Given
    path = MagicMock()
    path.exists.return_value = True
    path.read_text.return_value = ""
    security.store_path = path

    # When
    store = security.load_store()

    # Then
    assert store == {}


def test_save_store_writes_jsonified_data(security):
    # Given
    path = MagicMock()
    security.store_path = path

    # When
    security.save_store({"john": "doe"})

    # Then
    path.write_text.assert_called_with('{"john": "doe"}')


# ---------------------------------------------------
#  USER SERVICE METHODS
# ----------------------------------------------------


def test_create_default_user_stores_new_data(security):
    # Given
    security.load_store = MagicMock(return_value={"any": "any"})
    security.save_store = MagicMock()

    # When
    security.create_default_user("demo", "demo")

    # Then
    security.load_store.assert_called_with()
    security.save_store.assert_called_with({"demo": "demo", "any": "any"})


def test_delete_user_stores_updated_data(security):
    # Given
    security.load_store = MagicMock(return_value={"demo": "demo"})
    security.save_store = MagicMock()

    # When
    security.delete_user("demo")

    # Then
    security.load_store.assert_called_with()
    security.save_store.assert_called_with({})


@pytest.mark.parametrize("user_id, expected", [("demo", "demo"), ("any", None)])
def test_get_user_returns_stored_user_id(security, user_id, expected):
    # Given
    security.load_store = MagicMock(return_value={"demo": "demo"})

    # When
    result = security.get_user(user_id)

    # Then
    assert result == expected


def test_edit_user_does_nothing(security):
    # Given
    security.load_store = MagicMock()
    security.save_store = MagicMock()

    # When
    security.edit_user("demo")

    # Then
    security.load_store.assert_not_called()
    security.save_store.assert_not_called()


def test_change_password_stores_updated_data(security):
    # Given
    security.load_store = MagicMock(return_value={"demo": "demo"})
    security.save_store = MagicMock()

    # When
    security.change_password("demo", "admin")

    # Then
    security.load_store.assert_called_with()
    security.save_store.assert_called_with({"demo": "admin"})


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
def test_login_checks_credentials(security, user_id, password, expected):
    # Given
    security.load_store = MagicMock(return_value={"demo": "demo"})

    # When
    credentials = dict(user_id=user_id, password=password)
    result = security.login(credentials)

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
def test_login_updates_current_user(security, user_id, password, expected):
    # Given
    security.load_store = MagicMock(return_value={"demo": "demo"})

    # When
    credentials = dict(user_id=user_id, password=password)
    security.login(credentials)

    # Then
    assert security._current_user is expected


def test_logout_updates_current_user(security):
    # Given
    security._current_user = "demo"

    # When
    security.logout()

    # Then
    assert security._current_user is None


def test_get_current_user_returns_private_property(security):
    # Given
    security._current_user = object()

    # When
    user = security.get_current_user()

    # Then
    assert user == security._current_user


@pytest.mark.parametrize("user, expected", [("demo", True), (None, False)])
def test_is_authenticated_compares_user_with_current_user(security, user, expected):
    # Given
    security._current_user = user

    # When
    result = security.is_authenticated(user)

    # Then
    assert result is expected
