import inspect
import pytest
from pigal_flask.mixins import RBACServiceMixin


# ---------------------------------------------------
#  ARCHITECTURE
# ----------------------------------------------------


def test_cannot_be_instantiated():
    # Then
    with pytest.raises(TypeError, match="abstract"):
        RBACServiceMixin()


def test_get_current_user_is_abstract_method():
    # Given
    method = RBACServiceMixin.get_current_user
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self"]


def test_is_authenticated_is_abstract_method():
    # Given
    method = RBACServiceMixin.is_authenticated
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self", "user"]


def test_has_roles_is_abstract_method():
    # Given
    method = RBACServiceMixin.has_roles
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self", "user", "roles"]


def test_has_permissions_is_abstract_method():
    # Given
    method = RBACServiceMixin.has_permissions
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self", "user", "permissions"]
