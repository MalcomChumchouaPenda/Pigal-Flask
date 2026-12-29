import inspect
import pytest
from pigal_flask.mixins import RoleServiceMixin


# ---------------------------------------------------
#  CONTRACTS
# ----------------------------------------------------


def test_cannot_be_instantiated():
    # Given / When / Then
    with pytest.raises(TypeError, match="abstract"):
        RoleServiceMixin()


def test_create_role_as_abstract_method():
    # Given
    method = RoleServiceMixin.create_role

    # When / Then
    assert method.__isabstractmethod__ is True


def test_create_role_requires_role_id():
    # Given
    signature = inspect.signature(RoleServiceMixin.create_role)

    # When / Then
    assert list(signature.parameters) == ["self", "role_id", "kwargs"]


def test_get_role_as_abstract_method():
    # Given
    method = RoleServiceMixin.get_role

    # When / Then
    assert method.__isabstractmethod__ is True


def test_get_role_requires_role_id():
    # Given
    signature = inspect.signature(RoleServiceMixin.get_role)

    # When / Then
    assert list(signature.parameters) == ["self", "role_id"]


def test_delete_role_as_abstract_method():
    # Given
    method = RoleServiceMixin.delete_role

    # When / Then
    assert method.__isabstractmethod__ is True


def test_delete_role_requires_role_id():
    # Given
    signature = inspect.signature(RoleServiceMixin.delete_role)

    # When / Then
    assert list(signature.parameters) == ["self", "role_id"]


def test_edit_role_as_abstract_method():
    # Given
    method = RoleServiceMixin.edit_role

    # When / Then
    assert method.__isabstractmethod__ is True


def test_edit_role_requires_role_id():
    # Given
    signature = inspect.signature(RoleServiceMixin.edit_role)

    # When / Then
    assert list(signature.parameters) == ["self", "role_id", "kwargs"]


def test_assign_role_as_abstract_method():
    # Given
    method = RoleServiceMixin.assign_role

    # When / Then
    assert method.__isabstractmethod__ is True


def test_assign_role_requires_user_and_role_id():
    # Given
    signature = inspect.signature(RoleServiceMixin.assign_role)

    # When / Then
    assert list(signature.parameters) == ["self", "user", "role_id"]


def test_revoke_role_as_abstract_method():
    # Given
    method = RoleServiceMixin.revoke_role

    # When / Then
    assert method.__isabstractmethod__ is True


def test_revoke_role_requires_user_and_role_id():
    # Given
    signature = inspect.signature(RoleServiceMixin.revoke_role)

    # When / Then
    assert list(signature.parameters) == ["self", "user", "role_id"]


def test_assign_permission_as_abstract_method():
    # Given
    method = RoleServiceMixin.assign_permission

    # When / Then
    assert method.__isabstractmethod__ is True


def test_assign_permission_requires_user_and_permission():
    # Given
    signature = inspect.signature(RoleServiceMixin.assign_permission)

    # When / Then
    assert list(signature.parameters) == ["self", "user", "permission"]


def test_revoke_permission_as_abstract_method():
    # Given
    method = RoleServiceMixin.revoke_permission

    # When / Then
    assert method.__isabstractmethod__ is True


def test_revoke_permission_requires_user_and_permission():
    # Given
    signature = inspect.signature(RoleServiceMixin.revoke_permission)

    # When / Then
    assert list(signature.parameters) == ["self", "user", "permission"]
