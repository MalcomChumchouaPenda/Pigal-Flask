import pytest
from unittest.mock import MagicMock
from pigal_flask.mixins.security import RBACAccessControllerMixin


# ----------------------------------------------------
#  INITIATORS
# ----------------------------------------------------


@pytest.fixture
def mixin():
    # Given
    return RBACAccessControllerMixin()


def test_init_protection_sets_default_rbac_error_handler_id(mixin):
    # When
    mixin.init_protection("any")

    # Then
    assert mixin.rbac_error_handler_id == "any"


# ----------------------------------------------------
#  DECORATORS
# ----------------------------------------------------


@pytest.fixture
def current_app(monkeypatch):
    # Given
    err_handler = MagicMock()
    api = MagicMock()
    mock_app = MagicMock()
    mock_app.extensions = dict(api=api, err_handler=err_handler)
    monkeypatch.setattr("pigal_flask.mixins.security.current_app", mock_app)
    return mock_app


@pytest.fixture
def configured_mixin(mixin):
    # Given
    mixin.rbac_error_handler_id = "err_handler"
    return mixin


def test_require_login_registers_protection_into_decorated(configured_mixin):
    # Given
    mixin = configured_mixin

    # When
    @mixin.require_login
    def func():
        return "Hello"

    # Then
    assert func._login_required is True


def test_require_login_allows_authenticated_user(configured_mixin, current_app):
    # Given
    mixin = configured_mixin
    api = current_app.extensions["api"]
    api.authentication.is_authenticated.return_value = True

    # When
    @mixin.require_login
    def func():
        return "Hello"

    # Then
    assert func() == "Hello"


def test_require_login_rejects_anonymous(configured_mixin, current_app):
    # Given
    mixin = configured_mixin
    api = current_app.extensions["api"]
    api.authentication.is_authenticated.return_value = False
    error_handler = current_app.extensions["err_handler"]
    error_handler.handle_unauthenticated.return_value = "Login please"

    # When
    @mixin.require_login
    def func():
        return "Hello"

    # Then
    assert func() == "Login please"


def test_accept_roles_registers_protection_into_decorated(configured_mixin):
    # Given
    mixin = configured_mixin

    # When
    @mixin.accept_roles("admin", "other")
    def func():
        return "Hi"

    # Then
    assert func._accepted_roles == ["admin", "other"]


def test_accept_roles_allows_authorized_user(configured_mixin, current_app):
    # Given
    mixin = configured_mixin
    api = current_app.extensions["api"]
    api.authentication.is_authenticated.return_value = True
    api.authorization.has_roles.return_value = True
    error_handler = current_app.extensions["err_handler"]
    error_handler.handle_access_denied.return_value = "No permission"

    # When
    @mixin.accept_roles("admin")
    def func():
        return "Hi"

    # Then
    assert func() == "Hi"


def test_accept_roles_rejects_missing_role(configured_mixin, current_app):
    # Given
    mixin = configured_mixin
    api = current_app.extensions["api"]
    api.authentication.is_authenticated.return_value = True
    api.authorization.has_roles.return_value = False
    error_handler = current_app.extensions["err_handler"]
    error_handler.handle_access_denied.return_value = "No permission"

    # When
    @mixin.accept_roles("admin")
    def func():
        return "Hi"

    # Then
    assert func() == "No permission"


def test_accept_permissions_registers_protection_into_decorated(configured_mixin):
    # Given
    mixin = configured_mixin

    # When
    @mixin.accept_permissions("any.do_something")
    def func():
        return "Hi"

    # Then
    assert func._accepted_permissions == ["any.do_something"]


def test_accept_permissions_allows_authorized_user(configured_mixin, current_app):
    # Given
    mixin = configured_mixin
    api = current_app.extensions["api"]
    api.authentication.is_authenticated.return_value = True
    api.authorization.has_permissions.return_value = True
    error_handler = current_app.extensions["err_handler"]
    error_handler.handle_access_denied.return_value = "No permission"

    # When
    @mixin.accept_permissions("any.do_something")
    def func():
        return "Hi"

    # Then
    assert func() == "Hi"


def test_accept_permissions_rejects_missing_role(configured_mixin, current_app):
    # Given
    mixin = configured_mixin
    api = current_app.extensions["api"]
    api.authentication.is_authenticated.return_value = True
    api.authorization.has_permissions.return_value = False
    error_handler = current_app.extensions["err_handler"]
    error_handler.handle_access_denied.return_value = "No permission"

    # When
    @mixin.accept_permissions("any.do_something")
    def func():
        return "Hi"

    # Then
    assert func() == "No permission"
