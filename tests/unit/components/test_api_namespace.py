import pytest
from flask_restx import Namespace, fields
from pigal_flask.components import APINamespace


def test_is_namespace():
    assert issubclass(APINamespace, Namespace)


@pytest.fixture
def ns():
    # Given
    return APINamespace("demo")

def test_has_name(ns):
    # Then
    assert ns.name == "demo"


def test_model_creates_prefixed_api_model(ns):
    # When
    model = ns.model("User", {"id": fields.Integer})

    # Then
    assert "id" in model
    assert "demo_User" in ns.models
    assert model.name == "demo_User"

