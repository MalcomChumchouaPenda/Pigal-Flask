import inspect
import pytest
from unittest.mock import MagicMock
from pigal_flask.mixins.security import AuthorizationMixin


# ---------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


def test_cannot_be_instantiated():
    # Given / When / Then
    with pytest.raises(TypeError, match="abstract"):
        AuthorizationMixin()



@pytest.fixture
def mixin():
    # Given
    class FakeSecurity(AuthorizationMixin):
        create_default_role = MagicMock()
        create_default_permission = MagicMock()
        assign_default_role = MagicMock()
        assign_default_permission = MagicMock()
        has_role = MagicMock()
        has_permission = MagicMock()
    return FakeSecurity()


# ---------------------------------------------------
#  DEFAULT ROLES / PERMISSIONS METHODS
# ----------------------------------------------------


def test_create_default_role_as_abstract_method():
    # Given
    method = AuthorizationMixin.create_default_role

    # When / Then
    assert method.__isabstractmethod__ is True


def test_create_default_role_requires_role_id():
    # Given
    signature = inspect.signature(AuthorizationMixin.create_default_role)

    # When / Then
    assert list(signature.parameters) == ["self", "role_id", "kwargs"]


def test_create_default_permission_as_abstract_method():
    # Given
    method = AuthorizationMixin.create_default_permission

    # When / Then
    assert method.__isabstractmethod__ is True


def test_create_default_permission_requires_permission_id():
    # Given
    signature = inspect.signature(AuthorizationMixin.create_default_permission)

    # When / Then
    assert list(signature.parameters) == ["self", "permission_id", "kwargs"]


def test_assign_default_role_as_abstract_method():
    # Given
    method = AuthorizationMixin.assign_default_role

    # When / Then
    assert method.__isabstractmethod__ is True


def test_assign_default_role_requires_user_and_role():
    # Given
    signature = inspect.signature(AuthorizationMixin.assign_default_role)

    # When / Then
    assert list(signature.parameters) == ["self", "user", "role"]


def test_assign_default_permission_as_abstract_method():
    # Given
    method = AuthorizationMixin.assign_default_permission

    # When / Then
    assert method.__isabstractmethod__ is True


def test_assign_default_permission_requires_user_and_permission():
    # Given
    signature = inspect.signature(AuthorizationMixin.assign_default_permission)

    # When / Then
    assert list(signature.parameters) == ["self", "user", "permission"]


# ---------------------------------------------------
#  AUTHORIZATIONS METHODS
# ----------------------------------------------------


def test_has_role_as_abstract_method():
    # Given
    method = AuthorizationMixin.has_role

    # When / Then
    assert method.__isabstractmethod__ is True


def test_has_role_requires_user_and_role_id():
    # Given
    signature = inspect.signature(AuthorizationMixin.has_role)

    # When / Then
    assert list(signature.parameters) == ["self", "user", "role_id"]


def test_has_permission_as_abstract_method():
    # Given
    method = AuthorizationMixin.has_permission

    # When / Then
    assert method.__isabstractmethod__ is True


def test_has_permission_requires_user_and_permission():
    # Given
    signature = inspect.signature(AuthorizationMixin.has_permission)

    # When / Then
    assert list(signature.parameters) == ["self", "user", "permission"]


def test_has_roles_calls_has_role_for_each_role(mixin):
    # Given
    mixin.has_role.return_value = False

    # When
    result = mixin.has_roles("demo", "role_a", "role_b")

    # Then
    mixin.has_role.assert_any_call("demo", "role_a")
    mixin.has_role.assert_any_call("demo", "role_b")
    assert mixin.has_role.call_count == 2
    assert result is False


def test_has_roles_calls_has_role_until_true(mixin):
    # Given
    mixin.has_role.return_value = True

    # When
    result = mixin.has_roles("demo", "role_a", "role_b")

    # Then
    assert mixin.has_role.call_count == 1
    assert result is True


def test_has_permissions_calls_has_permission_for_each_permission(mixin):
    # Given
    mixin.has_permission.return_value = False

    # When
    result = mixin.has_permissions("demo", "permission_a", "permission_b")

    # Then
    mixin.has_permission.assert_any_call("demo", "permission_a")
    mixin.has_permission.assert_any_call("demo", "permission_b")
    assert mixin.has_permission.call_count == 2
    assert result is False


def test_has_permissions_calls_has_permission_until_true(mixin):
    # Given
    mixin.has_permission.return_value = True

    # When
    result = mixin.has_permissions("demo", "permission_a", "permission_b")

    # Then
    assert mixin.has_permission.call_count == 1
    assert result is True
