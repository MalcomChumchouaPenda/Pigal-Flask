import inspect
import pytest
from pigal_flask.mixins import DBSecurityMixin


# ---------------------------------------------------
#  ARCHITECTURE
# ----------------------------------------------------


def test_cannot_be_instantiated():
    # Then
    with pytest.raises(TypeError, match="abstract"):
        DBSecurityMixin()


def test_init_store_is_abstract_method():
    # Given
    method = DBSecurityMixin.init_store
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self", "path", "key"]


def test_load_store_is_abstract_method():
    # Given
    method = DBSecurityMixin.load_store
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self"]


def test_save_store_is_abstract_method():
    # Given
    method = DBSecurityMixin.save_store
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self", "data"]


def test_get_current_user_is_abstract_method():
    # Given
    method = DBSecurityMixin.get_current_user
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self"]


def test_create_user_is_abstract_method():
    # Given
    method = DBSecurityMixin.create_user
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self", "identifier", "password"]


def test_login_is_abstract_method():
    # Given
    method = DBSecurityMixin.login
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self", "identifier", "password"]


def test_logout_is_abstract_method():
    # Given
    method = DBSecurityMixin.logout
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self"]


def test_is_authenticated_is_abstract_method():
    # Given
    method = DBSecurityMixin.is_authenticated
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self", "user"]


def test_has_authenticated_user_is_abstract_method():
    # Given
    method = DBSecurityMixin.has_authenticated_user
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self"]
