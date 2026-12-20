import os
import pytest
from click.testing import CliRunner
from pigal_flask.commands import create_module


@pytest.fixture(scope="module")
def simple_project(tmp_path_factory):
    # Given
    simple_project = tmp_path_factory.mktemp("test")
    (simple_project / "app").mkdir(parents=True)
    (simple_project / "modules").mkdir()
    return simple_project


@pytest.fixture(scope="module")
def basic_module(simple_project, change_dir):
    # Given
    runner = CliRunner()

    # When
    with change_dir(simple_project):
        result = runner.invoke(create_module, ["my_module"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    assert result.exit_code == 0
    return simple_project / "modules/my_module"


def test_create_module_structure(basic_module):
    # Then
    assert os.path.isdir(str(basic_module / "static"))
    assert os.path.isdir(str(basic_module / "templates/my_module"))
    assert os.path.isfile(str(basic_module / "navigation.py"))
    assert os.path.isfile(str(basic_module / "pages.py"))
    assert os.path.isfile(str(basic_module / "resources.py"))


def test_create_module_pages(basic_module):
    # When
    file_name = basic_module / "pages.py"
    with open(file_name, "rt") as file:
        code = file.read()

    # Then
    assert "from flask import Blueprint" in code
    assert 'bp = Blueprint("my_module", __name__)' in code


def test_create_module_resources(basic_module):
    # When
    file_name = basic_module / "resources.py"
    with open(file_name, "rt") as file:
        code = file.read()

    # Then
    assert "from flask_restx import Namespace" in code
    assert 'ns = Namespace("my_module")' in code


def test_fails_outside_simple_project(tmp_path, monkeypatch):
    # Given
    monkeypatch.chdir(tmp_path)
    runner = CliRunner()

    # When
    result = runner.invoke(create_module, ["my_module"])

    # Then
    assert result.exit_code != 0
    assert "create-module must be executed from project dir" in result.output


def test_create_default_module_navigation(basic_module):
    # When
    file_name = basic_module / "navigation.py"
    with open(file_name, "rt") as file:
        code = file.read()

    # Then
    assert 'label="MyModule"' in code


@pytest.fixture(scope="module")
def custom_module(simple_project, change_dir):
    # Given
    runner = CliRunner()
    custom_args = ["--name", "MyCustomModule"]

    # When
    with change_dir(simple_project):
        result = runner.invoke(create_module, ["custom_module"] + custom_args)

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    assert result.exit_code == 0
    return simple_project / "modules/custom_module"


def test_create_custom_module_navigation(custom_module):
    # When
    file_name = custom_module / "navigation.py"
    with open(file_name, "rt") as file:
        code = file.read()

    # Then
    assert 'label="MyCustomModule"' in code
