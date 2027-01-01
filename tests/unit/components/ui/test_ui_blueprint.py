import pytest
from unittest.mock import MagicMock
from pigal_flask.components.ui import UIBlueprint


# ----------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_extends_blueprint():
    # Given
    from flask import Blueprint

    # When / Then
    assert issubclass(UIBlueprint, Blueprint)


def test_extends_name_provider_mixin():
    # Given
    from pigal_flask.mixins import NameProviderMixin

    # When / Then
    assert issubclass(UIBlueprint, NameProviderMixin)


def test_extends_rbac_protection_mixin():
    # Given
    from pigal_flask.mixins import RBACAccessControllerMixin

    # When / Then
    assert issubclass(UIBlueprint, RBACAccessControllerMixin)


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


@pytest.fixture
def before_instanciation(monkeypatch):
    # Given
    class_name = "pigal_flask.components.ui.RBACAccessControllerMixin"
    init_method_name = class_name + ".init_protection"
    monkeypatch.setattr(init_method_name, MagicMock())


@pytest.fixture
def bp(before_instanciation):
    # Given
    before_instanciation
    return UIBlueprint("my_demo", __name__)


def test_has_name(bp):
    # When / Then
    assert bp.name == "my_demo"


def test_has_import_name(bp):
    # When / Then
    assert bp.import_name == __name__


def test_has_generated_template_folder(bp):
    # When / Then
    assert bp.template_folder == "./templates"


def test_has_generated_url_prefix(bp):
    # When / Then
    assert bp.url_prefix == "/my-demo"


@pytest.mark.usefixtures("before_instanciation")
def test_has_no_prefix_for_home():
    # Given
    bp = UIBlueprint("home", __name__)

    # When / Then
    assert bp.url_prefix == "/"


def test_has_default_theme(bp):
    # When / Then
    assert bp.default_theme is None


@pytest.mark.usefixtures("before_instanciation")
def test_can_init_default_theme():
    # Given
    bp = UIBlueprint("home", __name__, default_theme="some")

    # When / Then
    assert bp.default_theme == "some"


def test_calls_init_protection_with_ui(bp):
    # When / Then
    bp.init_protection.assert_called_once_with("ui")
