import pytest
from unittest.mock import MagicMock
from pigal_flask.components.api import APINamespace


# ----------------------------------------------------
#  HERITAGE
# ----------------------------------------------------


def test_extends_namespace():
    # Given
    from flask_restx import Namespace

    # Then
    assert issubclass(APINamespace, Namespace)


def test_extends_naming_mixin():
    # Given
    from pigal_flask.mixins import NamingMixin

    # Then
    assert issubclass(APINamespace, NamingMixin)


def test_extends_rbac_protection_mixin():
    # Given
    from pigal_flask.mixins import RBACProtectionMixin

    # Then
    assert issubclass(APINamespace, RBACProtectionMixin)


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


@pytest.fixture
def ns(monkeypatch):
    # Given
    init_method_name = "init_rbac_protection"
    mixin_name = "pigal_flask.components.api.RBACProtectionMixin"
    monkeypatch.setattr(f"{mixin_name}.{init_method_name}", MagicMock())
    return APINamespace("my_demo")


def test_has_name(ns):
    # Then
    assert ns.name == "my_demo"


def test_has_generated_path(ns):
    # Then
    assert ns.path == "/my-demo"


def test_calls_init_rbac_protection_with_api(ns):
    # Then
    ns.init_rbac_protection.assert_called_once_with("api")
