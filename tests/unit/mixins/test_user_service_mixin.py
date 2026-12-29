import inspect
import pytest
from pigal_flask.mixins import UserServiceMixin


# ---------------------------------------------------
#  CONTRACTS
# ----------------------------------------------------


def test_cannot_be_instantiated():
    # Given / When / Then
    with pytest.raises(TypeError, match="abstract"):
        UserServiceMixin()


def test_create_user_as_abstract_method():
    # Given
    method = UserServiceMixin.create_user

    # When / Then
    assert method.__isabstractmethod__ is True


def test_create_user_requires_user_id_and_password():
    # Given
    signature = inspect.signature(UserServiceMixin.create_user)

    # When / Then
    assert list(signature.parameters) == ["self", "user_id", "password", "kwargs"]


def test_delete_user_as_abstract_method():
    # Given
    method = UserServiceMixin.delete_user

    # When / Then
    assert method.__isabstractmethod__ is True


def test_delete_user_requires_user_id():
    # Given
    signature = inspect.signature(UserServiceMixin.delete_user)

    # When / Then
    assert list(signature.parameters) == ["self", "user_id"]


def test_get_user_as_abstract_method():
    # Given
    method = UserServiceMixin.get_user

    # When / Then
    assert method.__isabstractmethod__ is True


def test_get_user_requires_user_id():
    # Given
    signature = inspect.signature(UserServiceMixin.get_user)

    # When / Then
    assert list(signature.parameters) == ["self", "user_id"]


def test_edit_user_as_abstract_method():
    # Given
    method = UserServiceMixin.edit_user

    # When / Then
    assert method.__isabstractmethod__ is True


def test_edit_user_requires_user_id():
    # Given
    signature = inspect.signature(UserServiceMixin.edit_user)

    # When / Then
    assert list(signature.parameters) == ["self", "user_id", "kwargs"]


def test_change_password_as_abstract_method():
    # Given
    method = UserServiceMixin.change_password

    # When / Then
    assert method.__isabstractmethod__ is True


def test_change_password_requires_user_id_and_password():
    # Given
    signature = inspect.signature(UserServiceMixin.change_password)

    # When / Then
    assert list(signature.parameters) == ["self", "user_id", "password"]
