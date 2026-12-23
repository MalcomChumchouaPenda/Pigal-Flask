import inspect
import pytest
from pigal_flask.interfaces import RBACMixin


# ---------------------------------------------------
#  ARCHITECTURE
# ----------------------------------------------------


def test_rbac_mixin_cannot_be_instantiated():
    # Then
    with pytest.raises(TypeError, match="abstract"):
        RBACMixin()


def test_get_current_user_is_abstract_method():
    # Given
    method = RBACMixin.get_current_user
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self"]


def test_is_authenticated_is_abstract_method():
    # Given
    method = RBACMixin.is_authenticated
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self", "user"]


def test_has_roles_is_abstract_method():
    # Given
    method = RBACMixin.has_roles
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self", "user", "roles"]


def test_has_permissions_is_abstract_method():
    # Given
    method = RBACMixin.has_permissions
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self", "user", "permissions"]
