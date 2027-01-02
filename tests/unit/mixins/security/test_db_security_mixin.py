import inspect
import pytest
from unittest.mock import MagicMock
from pigal_flask.mixins.security import DBSecurityMixin


# ---------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


def test_cannot_be_instantiated():
    # Given / When / Then
    with pytest.raises(TypeError, match="abstract"):
        DBSecurityMixin()


# ---------------------------------------------------
#  CONFIGURATION
# ----------------------------------------------------


def test_init_security_options_as_abstract_method():
    # Given
    method = DBSecurityMixin.init_security_options

    # When / Then
    assert method.__isabstractmethod__ is True


def test_init_security_options_requires_options():
    # Given
    signature = inspect.signature(DBSecurityMixin.init_security_options)

    # When / Then
    assert list(signature.parameters) == ["self", "options"]


# ---------------------------------------------------
#  DEFAULT USER METHODS
# ----------------------------------------------------


def test_create_default_user_as_abstract_method():
    # Given
    method = DBSecurityMixin.create_default_user

    # When / Then
    assert method.__isabstractmethod__ is True


def test_create_default_user_requires_user_id_and_password():
    # Given
    signature = inspect.signature(DBSecurityMixin.create_default_user)

    # When / Then
    assert list(signature.parameters) == ["self", "user_id", "password", "kwargs"]


# ---------------------------------------------------
#  AUTHENTICATION METHODS
# ----------------------------------------------------


def test_login_as_abstract_method():
    # Given
    method = DBSecurityMixin.login

    # When / Then
    assert method.__isabstractmethod__ is True


def test_login_requires_credentials():
    # Given
    signature = inspect.signature(DBSecurityMixin.login)

    # When / Then
    assert list(signature.parameters) == ["self", "credentials"]


def test_logout_as_abstract_method():
    # Given
    method = DBSecurityMixin.logout

    # When / Then
    assert method.__isabstractmethod__ is True


def test_logout_requires_nothing():
    # Given
    signature = inspect.signature(DBSecurityMixin.logout)

    # When / Then
    assert list(signature.parameters) == ["self"]


def test_get_current_user_as_abstract_method():
    # Given
    method = DBSecurityMixin.get_current_user

    # When / Then
    assert method.__isabstractmethod__ is True


def test_get_current_user_requires_nothing():
    # Given
    signature = inspect.signature(DBSecurityMixin.get_current_user)

    # When / Then
    assert list(signature.parameters) == ["self"]


def test_is_authenticated_as_abstract_method():
    # Given
    method = DBSecurityMixin.is_authenticated

    # When / Then
    assert method.__isabstractmethod__ is True


def test_is_authenticated_requires_user_id():
    # Given
    signature = inspect.signature(DBSecurityMixin.is_authenticated)

    # When / Then
    assert list(signature.parameters) == ["self", "user_id"]


def test_has_authenticated_user_check_current_user_status():
    # Given
    class FakeSecurity(DBSecurityMixin):
        init_security_options = MagicMock()
        create_default_user = MagicMock()
        login = MagicMock()
        logout = MagicMock()
        get_current_user = MagicMock()
        is_authenticated = MagicMock()

    # When
    security = FakeSecurity()
    result = security.has_authenticated_user()

    # Then
    security.get_current_user.assert_called_with()
    security.is_authenticated.assert_called_with(security.get_current_user.return_value)
    assert security.is_authenticated.return_value is result
