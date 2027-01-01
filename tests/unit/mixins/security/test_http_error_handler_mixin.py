import pytest
from unittest.mock import MagicMock
from werkzeug.exceptions import HTTPException
from pigal_flask.mixins.security import HTTPErrorHandlerMixin


# ----------------------------------------------------
#  INITIATORS
# ----------------------------------------------------


@pytest.fixture
def mixin():
    # Given
    return HTTPErrorHandlerMixin()


def test_init_http_error_handlers_sets_default_http_exception_handler(mixin):
    # When
    mixin.init_http_error_handlers()

    # Then
    assert mixin._http_exception_handler is None


def test_init_http_error_handlers_sets_default_exception_handler(mixin):
    # When
    mixin.init_http_error_handlers()

    # Then
    assert mixin._exception_handler is None


# ----------------------------------------------------
#  DECORATORS
# ----------------------------------------------------


def test_http_exception_handler_sets_private_http_exception_handler(mixin):
    # Given
    func = lambda: True

    # When
    mixin.http_exception_handler(func)

    # Then
    assert mixin._http_exception_handler is func


def test_exception_handler_sets_private_exception_handler(mixin):
    # Given
    func = lambda: True

    # When
    mixin.exception_handler(func)

    # Then
    assert mixin._exception_handler is func


# ----------------------------------------------------
#  BEHAVIORS
# ----------------------------------------------------


def test_register_http_error_handlers_calls_app_method(mixin):
    # Given
    app = MagicMock()
    mixin._http_exception_handler = MagicMock()
    mixin._exception_handler = MagicMock()
    method = app.register_error_handler

    # When
    mixin.register_http_error_handlers(app)

    # Then

    method.assert_any_call(HTTPException, mixin._http_exception_handler)
    method.assert_any_call(Exception, mixin._exception_handler)
