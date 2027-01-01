import pytest
from unittest.mock import MagicMock
from pigal_flask.components.ui import UITheme


# ----------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_extends_blueprint():
    # Given
    from flask import Blueprint

    # Then
    assert issubclass(UITheme, Blueprint)


def test_extends_name_provider_mixin():
    # Given
    from pigal_flask.mixins import NameProviderMixin

    # Then
    assert issubclass(UITheme, NameProviderMixin)


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


@pytest.fixture
def theme():
    # Given
    class MyCustomTheme(UITheme):
        name = "my_custom"

    return MyCustomTheme()


def test_has_name(theme):
    # Then
    assert theme.name == "my_custom"


def test_has_detected_import_name(theme):
    # Then
    assert theme.import_name == __name__


def test_has_generated_template_folder(theme):
    # Then
    assert theme.template_folder == "templates"


def test_has_generated_static_folder(theme):
    # Then
    assert theme.static_folder.endswith("static")


def test_has_generated_url_prefix(theme):
    # Then
    assert theme.url_prefix == "/_themes/my-custom"


def test_has_layouts_dict(theme):
    # Then
    assert theme.layouts == {}
