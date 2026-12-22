import pytest
from unittest.mock import MagicMock
from pigal_flask.internals import APINamespace


# ----------------------------------------------------
#  HERITAGE
# ----------------------------------------------------


def test_is_namespace():
    # Given
    from flask_restx import Namespace

    # Then
    assert issubclass(APINamespace, Namespace)


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


@pytest.fixture
def ns():
    # Given
    return APINamespace("demo")


def test_has_name(ns):
    # Then
    assert ns.name == "demo"


def test_has_api(ns):
    # Then
    assert ns.api is None


def test_has_rbac(ns):
    # Then
    assert ns.rbac is None


# ----------------------------------------------------
#  DECORATORS
# ----------------------------------------------------


@pytest.fixture
def ns_for_rbac(ns):
    # Given
    ns.api = MagicMock()
    ns.rbac = MagicMock()
    return ns


def test_login_required_allows_authenticated_user(ns_for_rbac):
    # Given
    ns = ns_for_rbac
    ns.rbac.is_authenticated.return_value = True

    # When
    @ns.require_login
    def func():
        return {"message": "Hello"}

    # Then
    assert func() == {"message": "Hello"}


def test_login_required_rejects_anonymous(ns_for_rbac):
    # Given
    ns = ns_for_rbac
    ns.rbac.is_authenticated.return_value = False
    ns.api.handle_unauthenticated.return_value = {"message": "Login please"}

    # When
    @ns.require_login
    def func():
        return {"message": "Hello"}

    # Then
    assert func() == {"message": "Login please"}


def test_roles_accepted_allows_authorized_user(ns_for_rbac):
    # Given
    ns = ns_for_rbac
    ns.rbac.is_authenticated.return_value = True
    ns.rbac.has_roles.return_value = True
    ns.api.handle_access_denied.return_value = {"message": "No permission"}

    # When
    @ns.accept_roles("admin")
    def func():
        return {"message": "Hi"}

    # Then
    assert func() == {"message": "Hi"}


def test_roles_accepted_rejects_missing_role(ns_for_rbac):
    # Given
    ns = ns_for_rbac
    ns.rbac.is_authenticated.return_value = True
    ns.rbac.has_roles.return_value = False
    ns.api.handle_access_denied.return_value = {"message": "No permission"}

    # When
    @ns.accept_roles("admin")
    def func():
        return {"message": "Hi"}

    # Then
    assert func() == {"message": "No permission"}


def test_roles_accepted_rejects_anonymous(ns_for_rbac):
    # Given
    ns = ns_for_rbac
    ns.rbac.is_authenticated.return_value = False
    ns.api.handle_unauthenticated.return_value = {"message": "Login please"}

    # When
    @ns.accept_roles("admin")
    def func():
        return {"message": "Hi"}

    # Then
    assert func() == {"message": "Login please"}


# ----------------------------------------------------
#  BEHAVIORS
# ----------------------------------------------------


def test_model_creates_prefixed_api_model(ns):
    # When
    model = ns.model("User", {})

    # Then
    assert "demo_User" in ns.models
    assert model.name == "demo_User"
