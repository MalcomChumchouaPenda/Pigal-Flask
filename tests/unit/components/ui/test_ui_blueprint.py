import pytest
from unittest.mock import MagicMock
from pigal_flask.components.ui import UIBlueprint


# ----------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_extends_blueprint():
    # Given
    from flask import Blueprint

    # Then
    assert issubclass(UIBlueprint, Blueprint)


def test_extends_naming_mixin():
    # Given
    from pigal_flask.mixins import NamingMixin

    # Then
    assert issubclass(UIBlueprint, NamingMixin)


def test_extends_rbac_protection_mixin():
    # Given
    from pigal_flask.mixins import RBACProtectionMixin

    # Then
    assert issubclass(UIBlueprint, RBACProtectionMixin)


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


@pytest.fixture
def bp(monkeypatch):
    # Given
    init_method_name = (
        "pigal_flask.components.ui.RBACProtectionMixin.init_rbac_protection"
    )
    monkeypatch.setattr(init_method_name, MagicMock())
    return UIBlueprint("my_demo", __name__)


def test_has_name(bp):
    # Then
    assert bp.name == "my_demo"


def test_has_import_name(bp):
    # Then
    assert bp.import_name == __name__


def test_has_generated_template_folder(bp):
    # Then
    assert bp.template_folder == "./templates"


def test_has_generated_url_prefix(bp):
    # Then
    assert bp.url_prefix == "/my-demo"


def test_has_no_prefix_for_home(monkeypatch):
    # Given
    init_method_name = (
        "pigal_flask.components.ui.RBACProtectionMixin.init_rbac_protection"
    )
    monkeypatch.setattr(init_method_name, MagicMock())
    bp = UIBlueprint("home", __name__)

    # Then
    assert bp.url_prefix == "/"


def test_calls_init_rbac_protection_with_ui(bp):
    # Then
    bp.init_rbac_protection.assert_called_once_with("ui")
