import pytest
from unittest.mock import MagicMock
from pigal_flask.internals import APINamespace


# ----------------------------------------------------
#  HERITAGE
# ----------------------------------------------------


def test_extends_namespace():
    # Given
    from flask_restx import Namespace

    # Then
    assert issubclass(APINamespace, Namespace)


def test_extends_rbac_protection_mixin():
    # Given
    from pigal_flask.interfaces import RBACProtectionMixin

    # Then
    assert issubclass(APINamespace, RBACProtectionMixin)


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


@pytest.fixture
def ns(monkeypatch):
    # Given
    init_method_name = "init_rbac_protection"
    mixin_name = "pigal_flask.internals.RBACProtectionMixin"
    monkeypatch.setattr(f"{mixin_name}.{init_method_name}", MagicMock())
    return APINamespace("demo")


def test_has_name(ns):
    # Then
    assert ns.name == "demo"


def test_calls_init_rbac_protection(ns):
    # Then
    ns.init_rbac_protection.assert_called_once()


# ----------------------------------------------------
#  BEHAVIORS
# ----------------------------------------------------


def test_model_creates_prefixed_api_model(ns):
    # When
    model = ns.model("User", {})

    # Then
    assert "demo_User" in ns.models
    assert model.name == "demo_User"
