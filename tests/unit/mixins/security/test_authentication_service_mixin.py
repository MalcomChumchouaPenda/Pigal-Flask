import inspect
import pytest
from unittest.mock import MagicMock
from pigal_flask.mixins.security import AuthenticationServiceMixin


# ---------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


def test_cannot_be_instantiated():
    # Given / When / Then
    with pytest.raises(TypeError, match="abstract"):
        AuthenticationServiceMixin()


# ---------------------------------------------------
#  DEFAULT USER METHODS
# ----------------------------------------------------


def test_create_default_user_as_abstract_method():
    # Given
    method = AuthenticationServiceMixin.create_default_user

    # When / Then
    assert method.__isabstractmethod__ is True


def test_create_default_user_requires_user_id_and_password():
    # Given
    signature = inspect.signature(AuthenticationServiceMixin.create_default_user)

    # When / Then
    assert list(signature.parameters) == ["self", "user_id", "password", "kwargs"]


# ---------------------------------------------------
#  AUTHENTICATION METHODS
# ----------------------------------------------------


def test_login_as_abstract_method():
    # Given
    method = AuthenticationServiceMixin.login

    # When / Then
    assert method.__isabstractmethod__ is True


def test_login_requires_credentials():
    # Given
    signature = inspect.signature(AuthenticationServiceMixin.login)

    # When / Then
    assert list(signature.parameters) == ["self", "credentials"]


def test_logout_as_abstract_method():
    # Given
    method = AuthenticationServiceMixin.logout

    # When / Then
    assert method.__isabstractmethod__ is True


def test_logout_requires_nothing():
    # Given
    signature = inspect.signature(AuthenticationServiceMixin.logout)

    # When / Then
    assert list(signature.parameters) == ["self"]


def test_get_current_user_as_abstract_method():
    # Given
    method = AuthenticationServiceMixin.get_current_user

    # When / Then
    assert method.__isabstractmethod__ is True


def test_get_current_user_requires_nothing():
    # Given
    signature = inspect.signature(AuthenticationServiceMixin.get_current_user)

    # When / Then
    assert list(signature.parameters) == ["self"]


def test_is_authenticated_as_abstract_method():
    # Given
    method = AuthenticationServiceMixin.is_authenticated

    # When / Then
    assert method.__isabstractmethod__ is True


def test_is_authenticated_requires_user_id():
    # Given
    signature = inspect.signature(AuthenticationServiceMixin.is_authenticated)

    # When / Then
    assert list(signature.parameters) == ["self", "user_id"]


def test_has_authenticated_user_check_current_user_status():
    # Given
    class FakeService(AuthenticationServiceMixin):
        create_default_user = MagicMock()
        login = MagicMock()
        logout = MagicMock()
        get_current_user = MagicMock()
        is_authenticated = MagicMock()

    # When
    service = FakeService()
    result = service.has_authenticated_user()

    # Then
    service.get_current_user.assert_called_with()
    service.is_authenticated.assert_called_with(service.get_current_user.return_value)
    assert service.is_authenticated.return_value is result
