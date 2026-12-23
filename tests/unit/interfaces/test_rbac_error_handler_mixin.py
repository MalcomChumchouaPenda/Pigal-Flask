import pytest
from unittest.mock import MagicMock
from pigal_flask.interfaces import RBACErrorHandlerMixin


# ----------------------------------------------------
#  INITIATORS
# ----------------------------------------------------


@pytest.fixture
def mixin():
    # Given
    return RBACErrorHandlerMixin()


def test_init_rbac_error_handlers_sets_default_unauthenticated_handler(mixin):
    # When
    mixin.init_rbac_error_handlers()

    # Then
    assert mixin._unauthenticated_handler is None


def test_init_rbac_error_handlers_sets_default_access_denied_handler(mixin):
    # When
    mixin.init_rbac_error_handlers()

    # Then
    assert mixin._access_denied_handler is None


def test_init_rbac_error_handlers_sets_default_rbac(mixin):
    # When
    mixin.init_rbac_error_handlers()

    # Then
    assert mixin.rbac is None


# ----------------------------------------------------
#  DECORATORS
# ----------------------------------------------------


def test_unauthenticated_handler_sets_private_unauthenticated_handler(mixin):
    # Given
    func = lambda: True

    # When
    mixin.unauthenticated_handler(func)

    # Then
    assert mixin._unauthenticated_handler is func


def test_access_denied_handler_sets_private_access_denied_handler(mixin):
    # Given
    func = lambda: True

    # When
    mixin.access_denied_handler(func)

    # Then
    assert mixin._access_denied_handler is func


# ----------------------------------------------------
#  BEHAVIORS
# ----------------------------------------------------


def test_handle_unauthenticated_calls_private_unauthenticated_handler(mixin):
    # Given
    mixin._unauthenticated_handler = MagicMock()

    # When
    mixin.handle_unauthenticated()

    # Then
    mixin._unauthenticated_handler.assert_called_with()


def test_handle_access_denied_calls_private_access_denied_handler(mixin):
    # Given
    mixin._access_denied_handler = MagicMock()

    # When
    mixin.handle_access_denied()

    # Then
    mixin._access_denied_handler.assert_called_with()
