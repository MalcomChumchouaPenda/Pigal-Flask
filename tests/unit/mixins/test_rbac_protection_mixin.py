import pytest
from unittest.mock import MagicMock
from pigal_flask.mixins import RBACProtectionMixin


# ----------------------------------------------------
#  INITIATORS
# ----------------------------------------------------


@pytest.fixture
def mixin():
    # Given
    return RBACProtectionMixin()


def test_init_rbac_protection_sets_default_rbac(mixin):
    # When
    mixin.init_rbac_protection()

    # Then
    assert mixin.rbac is None


def test_init_rbac_protection_sets_default_rbac_error_handler(mixin):
    # When
    mixin.init_rbac_protection()

    # Then
    assert mixin.rbac_error_handler is None


# ----------------------------------------------------
#  DECORATORS
# ----------------------------------------------------


@pytest.fixture
def configured_mixin(mixin):
    # Given
    mixin.rbac_error_handler = MagicMock()
    mixin.rbac = MagicMock()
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


def test_require_login_allows_authenticated_user(configured_mixin):
    # Given
    mixin = configured_mixin
    mixin.rbac.is_authenticated.return_value = True

    # When
    @mixin.require_login
    def func():
        return "Hello"

    # Then
    assert func() == "Hello"


def test_require_login_rejects_anonymous(configured_mixin):
    # Given
    mixin = configured_mixin
    mixin.rbac.is_authenticated.return_value = False
    error_handler = mixin.rbac_error_handler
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


def test_accept_roles_allows_authorized_user(configured_mixin):
    # Given
    mixin = configured_mixin
    mixin.rbac.is_authenticated.return_value = True
    mixin.rbac.has_roles.return_value = True
    error_handler = mixin.rbac_error_handler
    error_handler.handle_access_denied.return_value = "No permission"

    # When
    @mixin.accept_roles("admin")
    def func():
        return "Hi"

    # Then
    assert func() == "Hi"


def test_accept_roles_rejects_missing_role(configured_mixin):
    # Given
    mixin = configured_mixin
    mixin.rbac.is_authenticated.return_value = True
    mixin.rbac.has_roles.return_value = False
    error_handler = mixin.rbac_error_handler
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


def test_accept_permissions_allows_authorized_user(configured_mixin):
    # Given
    mixin = configured_mixin
    mixin.rbac.is_authenticated.return_value = True
    mixin.rbac.has_permissions.return_value = True
    error_handler = mixin.rbac_error_handler
    error_handler.handle_access_denied.return_value = "No permission"

    # When
    @mixin.accept_permissions("any.do_something")
    def func():
        return "Hi"

    # Then
    assert func() == "Hi"


def test_accept_permissions_rejects_missing_role(configured_mixin):
    # Given
    mixin = configured_mixin
    mixin.rbac.is_authenticated.return_value = True
    mixin.rbac.has_permissions.return_value = False
    error_handler = mixin.rbac_error_handler
    error_handler.handle_access_denied.return_value = "No permission"

    # When
    @mixin.accept_permissions("any.do_something")
    def func():
        return "Hi"

    # Then
    assert func() == "No permission"
