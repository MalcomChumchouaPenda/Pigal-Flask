from unittest.mock import MagicMock
import pytest
from flask import Blueprint
from pigal_flask.components import UIBlueprint


def test_is_blueprint():
    assert issubclass(UIBlueprint, Blueprint)


@pytest.fixture
def bp():
    # Given
    return UIBlueprint("demo", "any.pages")

def test_has_name(bp):
    # Then
    assert bp.name == "demo"


def test_has_import_name(bp):
    # Then
    assert bp.import_name == "any.pages"


def test_has_generated_template_folder(bp):
    # Then
    assert bp.template_folder == "./templates"


def test_has_generated_url_prefix(bp):
    # Then
    assert bp.url_prefix == "/demo"


def test_has_no_prefix_for_home():
    # Given
    bp = UIBlueprint("home", "any.pages")

    # Then
    assert bp.url_prefix == "/"


def test_has_rbac_property(bp):
    # Then
    assert bp.rbac is None



@pytest.fixture
def bp_with_rbac(bp):
    # Given
    rbac = MagicMock()
    bp.rbac = rbac
    return bp, rbac


def test_login_required_allows_authenticated_user(bp_with_rbac):
    # Given
    bp, rbac = bp_with_rbac
    rbac.is_authenticated.return_value = True

    # When
    @bp.require_login
    def view():
        return "Hello"

    # Then
    assert view() == "Hello"


def test_login_required_rejects_anonymous(bp_with_rbac):
    # Given
    bp, rbac = bp_with_rbac
    rbac.is_authenticated.return_value = False
    rbac.on_ui_unauthenticated_user.return_value = "Login please"

    # When
    @bp.require_login
    def view():
        return "Hello"

    # Then
    assert view() == "Login please"


def test_roles_accepted_allows_authorized_user(bp_with_rbac):
    # Given
    bp, rbac = bp_with_rbac
    rbac.is_authenticated.return_value = True
    rbac.has_roles.return_value = True
    rbac.on_ui_unauthorized_user.return_value = "No permission"

    # When
    @bp.accept_roles("admin")
    def view():
        return "Hi"

    # Then
    assert view() == "Hi"


def test_roles_accepted_rejects_missing_role(bp_with_rbac):
    # Given
    bp, rbac = bp_with_rbac
    rbac.is_authenticated.return_value = True
    rbac.has_roles.return_value = False
    rbac.on_ui_unauthorized_user.return_value = "No permission"

    # When
    @bp.accept_roles("admin")
    def view():
        return "Hi"

    # Then
    assert view() == "No permission"


def test_roles_accepted_rejects_anonymous(bp_with_rbac):
    # Given
    bp, rbac = bp_with_rbac
    rbac.is_authenticated.return_value = False
    rbac.on_ui_unauthenticated_user.return_value = "Login please"

    # When
    @bp.accept_roles("admin")
    def view():
        return "Hi"

    # Then
    assert view() == "Login please"

