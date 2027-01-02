import inspect
import pytest
from unittest.mock import MagicMock
from pigal_flask.mixins.security import AppSecurityMixin


# ---------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


def test_cannot_be_instantiated():
    # Given / When / Then
    with pytest.raises(TypeError, match="abstract"):
        AppSecurityMixin()


# ---------------------------------------------------
#  CONFIGURATION
# ----------------------------------------------------


def test_init_security_options_as_abstract_method():
    # Given
    method = AppSecurityMixin.init_security_options

    # When / Then
    assert method.__isabstractmethod__ is True


def test_init_security_options_requires_options():
    # Given
    signature = inspect.signature(AppSecurityMixin.init_security_options)

    # When / Then
    assert list(signature.parameters) == ["self", "options"]


# ---------------------------------------------------
#  DEFAULT USER METHODS
# ----------------------------------------------------


def test_create_default_user_as_abstract_method():
    # Given
    method = AppSecurityMixin.create_default_user

    # When / Then
    assert method.__isabstractmethod__ is True


def test_create_default_user_requires_user_id_and_password():
    # Given
    signature = inspect.signature(AppSecurityMixin.create_default_user)

    # When / Then
    assert list(signature.parameters) == ["self", "user_id", "password", "kwargs"]


# ---------------------------------------------------
#  AUTHENTICATION METHODS
# ----------------------------------------------------


def test_login_as_abstract_method():
    # Given
    method = AppSecurityMixin.login

    # When / Then
    assert method.__isabstractmethod__ is True


def test_login_requires_credentials():
    # Given
    signature = inspect.signature(AppSecurityMixin.login)

    # When / Then
    assert list(signature.parameters) == ["self", "credentials"]


def test_logout_as_abstract_method():
    # Given
    method = AppSecurityMixin.logout

    # When / Then
    assert method.__isabstractmethod__ is True


def test_logout_requires_nothing():
    # Given
    signature = inspect.signature(AppSecurityMixin.logout)

    # When / Then
    assert list(signature.parameters) == ["self"]


def test_get_current_user_as_abstract_method():
    # Given
    method = AppSecurityMixin.get_current_user

    # When / Then
    assert method.__isabstractmethod__ is True


def test_get_current_user_requires_nothing():
    # Given
    signature = inspect.signature(AppSecurityMixin.get_current_user)

    # When / Then
    assert list(signature.parameters) == ["self"]


def test_is_authenticated_as_abstract_method():
    # Given
    method = AppSecurityMixin.is_authenticated

    # When / Then
    assert method.__isabstractmethod__ is True


def test_is_authenticated_requires_user_id():
    # Given
    signature = inspect.signature(AppSecurityMixin.is_authenticated)

    # When / Then
    assert list(signature.parameters) == ["self", "user_id"]


@pytest.fixture
def security():
    # Given
    class FakeSecurity(AppSecurityMixin):
        init_security_options = MagicMock()
        create_default_user = MagicMock()
        create_default_role = MagicMock()
        create_default_permission = MagicMock()
        get_current_user = MagicMock()
        is_authenticated = MagicMock()
        login = MagicMock()
        logout = MagicMock()
        assign_default_role = MagicMock()
        assign_default_permission = MagicMock()
        has_role = MagicMock()
        has_permission = MagicMock()

    return FakeSecurity()


def test_has_authenticated_user_check_current_user_status(security):
    # When
    result = security.has_authenticated_user()

    # Then
    security.get_current_user.assert_called_with()
    security.is_authenticated.assert_called_with(security.get_current_user.return_value)
    assert security.is_authenticated.return_value is result


# ---------------------------------------------------
#  DEFAULT ROLES / PERMISSIONS METHODS
# ----------------------------------------------------


def test_create_default_role_as_abstract_method():
    # Given
    method = AppSecurityMixin.create_default_role

    # When / Then
    assert method.__isabstractmethod__ is True


def test_create_default_role_requires_role_id():
    # Given
    signature = inspect.signature(AppSecurityMixin.create_default_role)

    # When / Then
    assert list(signature.parameters) == ["self", "role_id", "kwargs"]


def test_create_default_permission_as_abstract_method():
    # Given
    method = AppSecurityMixin.create_default_permission

    # When / Then
    assert method.__isabstractmethod__ is True


def test_create_default_permission_requires_permission_id():
    # Given
    signature = inspect.signature(AppSecurityMixin.create_default_permission)

    # When / Then
    assert list(signature.parameters) == ["self", "permission_id", "kwargs"]


def test_assign_default_role_as_abstract_method():
    # Given
    method = AppSecurityMixin.assign_default_role

    # When / Then
    assert method.__isabstractmethod__ is True


def test_assign_default_role_requires_user_and_role():
    # Given
    signature = inspect.signature(AppSecurityMixin.assign_default_role)

    # When / Then
    assert list(signature.parameters) == ["self", "user", "role"]


def test_assign_default_permission_as_abstract_method():
    # Given
    method = AppSecurityMixin.assign_default_permission

    # When / Then
    assert method.__isabstractmethod__ is True


def test_assign_default_permission_requires_user_and_permission():
    # Given
    signature = inspect.signature(AppSecurityMixin.assign_default_permission)

    # When / Then
    assert list(signature.parameters) == ["self", "user", "permission"]


# ---------------------------------------------------
#  AUTHORIZATIONS METHODS
# ----------------------------------------------------


def test_has_role_as_abstract_method():
    # Given
    method = AppSecurityMixin.has_role

    # When / Then
    assert method.__isabstractmethod__ is True


def test_has_role_requires_user_and_role_id():
    # Given
    signature = inspect.signature(AppSecurityMixin.has_role)

    # When / Then
    assert list(signature.parameters) == ["self", "user", "role_id"]


def test_has_permission_as_abstract_method():
    # Given
    method = AppSecurityMixin.has_permission

    # When / Then
    assert method.__isabstractmethod__ is True


def test_has_permission_requires_user_and_permission():
    # Given
    signature = inspect.signature(AppSecurityMixin.has_permission)

    # When / Then
    assert list(signature.parameters) == ["self", "user", "permission"]


def test_has_roles_calls_has_role_for_each_role(security):
    # Given
    security.has_role.return_value = False

    # When
    result = security.has_roles("demo", "role_a", "role_b")

    # Then
    security.has_role.assert_any_call("demo", "role_a")
    security.has_role.assert_any_call("demo", "role_b")
    assert security.has_role.call_count == 2
    assert result is False


def test_has_roles_calls_has_role_until_true(security):
    # Given
    security.has_role.return_value = True

    # When
    result = security.has_roles("demo", "role_a", "role_b")

    # Then
    assert security.has_role.call_count == 1
    assert result is True


def test_has_permissions_calls_has_permission_for_each_permission(security):
    # Given
    security.has_permission.return_value = False

    # When
    result = security.has_permissions("demo", "permission_a", "permission_b")

    # Then
    security.has_permission.assert_any_call("demo", "permission_a")
    security.has_permission.assert_any_call("demo", "permission_b")
    assert security.has_permission.call_count == 2
    assert result is False


def test_has_permissions_calls_has_permission_until_true(security):
    # Given
    security.has_permission.return_value = True

    # When
    result = security.has_permissions("demo", "permission_a", "permission_b")

    # Then
    assert security.has_permission.call_count == 1
    assert result is True
