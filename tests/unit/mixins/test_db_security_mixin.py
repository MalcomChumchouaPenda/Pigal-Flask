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


def test_get_db_user_is_abstract_method():
    # Given
    method = DBSecurityMixin.get_db_user
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self"]


def test_create_db_user_is_abstract_method():
    # Given
    method = DBSecurityMixin.create_db_user
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self", "identifier", "password"]


def test_login_db_user_is_abstract_method():
    # Given
    method = DBSecurityMixin.login_db_user
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self", "identifier", "password"]


def test_logout_db_user_is_abstract_method():
    # Given
    method = DBSecurityMixin.logout_db_user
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


def test_on_unauthenticated_is_abstract_method():
    # Given
    method = DBSecurityMixin.on_unauthenticated
    signature = inspect.signature(method)

    # Then
    assert method.__isabstractmethod__ is True
    assert list(signature.parameters) == ["self"]
