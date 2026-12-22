import pytest
from unittest.mock import MagicMock
from pigal_flask.internals import UIBlueprint


# ----------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_is_blueprint():
    # Given
    from flask import Blueprint

    # Then
    assert issubclass(UIBlueprint, Blueprint)


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


@pytest.fixture
def bp():
    # Given
    return UIBlueprint("demo", __name__)


def test_has_name(bp):
    # Then
    assert bp.name == "demo"


def test_has_import_name(bp):
    # Then
    assert bp.import_name == __name__


def test_has_generated_template_folder(bp):
    # Then
    assert bp.template_folder == "./templates"


def test_has_generated_url_prefix(bp):
    # Then
    assert bp.url_prefix == "/demo"


def test_has_no_prefix_for_home():
    # Given
    bp = UIBlueprint("home", __name__)

    # Then
    assert bp.url_prefix == "/"


def test_has_rbac(bp):
    # Then
    assert bp.rbac is None


def test_has_ui(bp):
    # Then
    assert bp.ui is None


# ----------------------------------------------------
#  DECORATORS
# ----------------------------------------------------


@pytest.fixture
def bp_for_rbac(bp):
    # Given
    bp.ui = MagicMock()
    bp.rbac = MagicMock()
    return bp


def test_login_required_allows_authenticated_user(bp_for_rbac):
    # Given
    bp = bp_for_rbac
    bp.rbac.is_authenticated.return_value = True

    # When
    @bp.require_login
    def view():
        return "Hello"

    # Then
    assert view() == "Hello"


def test_login_required_rejects_anonymous(bp_for_rbac):
    # Given
    bp = bp_for_rbac
    bp.rbac.is_authenticated.return_value = False
    bp.ui.handle_unauthenticated.return_value = "Login please"

    # When
    @bp.require_login
    def view():
        return "Hello"

    # Then
    assert view() == "Login please"


def test_roles_accepted_allows_authorized_user(bp_for_rbac):
    # Given
    bp = bp_for_rbac
    bp.rbac.is_authenticated.return_value = True
    bp.rbac.has_roles.return_value = True
    bp.ui.handle_access_denied.return_value = "No permission"

    # When
    @bp.accept_roles("admin")
    def view():
        return "Hi"

    # Then
    assert view() == "Hi"


def test_roles_accepted_rejects_missing_role(bp_for_rbac):
    # Given
    bp = bp_for_rbac
    bp.rbac.is_authenticated.return_value = True
    bp.rbac.has_roles.return_value = False
    bp.ui.handle_access_denied.return_value = "No permission"

    # When
    @bp.accept_roles("admin")
    def view():
        return "Hi"

    # Then
    assert view() == "No permission"


def test_roles_accepted_rejects_anonymous(bp_for_rbac):
    # Given
    bp = bp_for_rbac
    bp.rbac.is_authenticated.return_value = False
    bp.ui.handle_unauthenticated.return_value = "Login please"

    # When
    @bp.accept_roles("admin")
    def view():
        return "Hi"

    # Then
    assert view() == "Login please"
