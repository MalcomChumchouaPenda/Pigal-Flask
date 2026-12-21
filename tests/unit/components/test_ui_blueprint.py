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