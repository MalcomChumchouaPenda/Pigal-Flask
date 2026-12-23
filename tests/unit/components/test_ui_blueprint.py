import pytest
from unittest.mock import MagicMock
from pigal_flask.components import UIBlueprint


# ----------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_extends_blueprint():
    # Given
    from flask import Blueprint

    # Then
    assert issubclass(UIBlueprint, Blueprint)


def test_extends_rbac_protection_mixin():
    # Given
    from pigal_flask.interfaces import RBACProtectionMixin

    # Then
    assert issubclass(UIBlueprint, RBACProtectionMixin)


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


@pytest.fixture
def bp(monkeypatch):
    # Given
    init_method_name = "init_rbac_protection"
    mixin_name = "pigal_flask.components.RBACProtectionMixin"
    monkeypatch.setattr(f"{mixin_name}.{init_method_name}", MagicMock())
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


def test_calls_init_rbac_protection(bp):
    # Then
    bp.init_rbac_protection.assert_called_once()
