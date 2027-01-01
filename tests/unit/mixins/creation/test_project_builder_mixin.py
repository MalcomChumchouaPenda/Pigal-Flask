import os
import pytest
from unittest.mock import MagicMock
from pigal_flask.mixins.creation import ProjectBuilderMixin


# ------------------------------------------------
#  PROPERTIES
# ------------------------------------------------


def test_has_default_templates_dir():
    # Given
    from pigal_flask.mixins.creation import __file__

    mixin_dir = os.path.dirname(__file__)
    mixin_dir = os.path.dirname(mixin_dir)
    expected = os.path.join(mixin_dir, "cookiecutters")

    # When / Then
    assert ProjectBuilderMixin.templates_dir == expected


# ------------------------------------------------
#  COOKIECUTTER RUNNING
# ------------------------------------------------


@pytest.fixture
def cookiecutter(monkeypatch):
    # Given
    mock_cookiecutter = MagicMock()
    monkeypatch.setattr("pigal_flask.mixins.creation.cookiecutter", mock_cookiecutter)
    return mock_cookiecutter


@pytest.fixture
def mixin():
    # Given
    return ProjectBuilderMixin()


def test_makedir_calls_cookiecutter_with_generated_template(mixin, cookiecutter):
    # Given
    extra_context = {"x": 1}
    root_dir = os.path.abspath("D:\templates")
    mixin.templates_dir = os.path.abspath("D:\templates")
    expected = os.path.join(mixin.templates_dir, "any")

    # When
    mixin.makedir(root_dir, "any", extra_context)

    # Then
    assert cookiecutter.call_args[0][0] == expected


def test_makedir_calls_cookiecutter_with_defaults_args(mixin, cookiecutter):
    # Given
    extra_context = {"x": 1}
    root_dir = os.path.abspath("D:\templates")
    mixin.templates_dir = os.path.abspath("D:\templates")

    # When
    mixin.makedir(root_dir, "any", extra_context)

    # Then
    assert cookiecutter.call_args[1]["no_input"] is True
    assert cookiecutter.call_args[1]["output_dir"] == root_dir
    assert cookiecutter.call_args[1]["extra_context"] == extra_context


def test_makedir_uses_cookiecutter_without_replace(mixin, cookiecutter):
    # Given
    extra_context = {"x": 1}
    root_dir = os.path.abspath("D:\templates")
    mixin.templates_dir = os.path.abspath("D:\templates")

    # When
    mixin.makedir(root_dir, "any", extra_context)

    # Then
    print(cookiecutter.call_args[1])
    assert cookiecutter.call_args[1]["overwrite_if_exists"] == False
    assert cookiecutter.call_args[1]["skip_if_file_exists"] == True


def test_makedir_uses_cookiecutter_with_replace(mixin, cookiecutter):
    # Given
    extra_context = {"x": 1}
    root_dir = os.path.abspath("D:\templates")
    mixin.templates_dir = os.path.abspath("D:\templates")

    # When
    mixin.makedir(root_dir, "any", extra_context, replace=True)

    # Then
    print(cookiecutter.call_args[1])
    assert cookiecutter.call_args[1]["overwrite_if_exists"] == True
    assert cookiecutter.call_args[1]["skip_if_file_exists"] == False
