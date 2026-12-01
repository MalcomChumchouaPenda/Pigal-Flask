import os
import pytest
from click.testing import CliRunner
from pigal_flask.commands import create_module


@pytest.fixture(scope="module")
def project_dir(tmp_path_factory):
    # Given
    project_dir = tmp_path_factory.mktemp("test")
    (project_dir / "app").mkdir(parents=True)
    (project_dir / "modules").mkdir()
    return project_dir


@pytest.fixture(scope="module")
def module_dir(project_dir, change_dir):
    # Given
    runner = CliRunner()

    # When
    with change_dir(project_dir):
        runner.invoke(create_module, ["my_module"])
    return project_dir / "my_module"


def test_create_module_structure(module_dir):
    # Then
    assert os.path.isdir(str(module_dir / "static"))
    assert os.path.isdir(str(module_dir / "templates/my_module"))
    assert os.path.isfile(str(module_dir / "config.py"))
    assert os.path.isfile(str(module_dir / "models.py"))
    assert os.path.isfile(str(module_dir / "resources.py"))
    assert os.path.isfile(str(module_dir / "services.py"))
    assert os.path.isfile(str(module_dir / "pages.py"))


def test_create_module_ui(module_dir):
    # When
    file_name = module_dir / "pages.py"
    with open(file_name, "rt") as file:
        code = file.read()

    # Then
    assert "from flask import Blueprint" in code
    assert 'bp = Blueprint("my_module", __name__)' in code


def test_create_module_api(module_dir):
    # When
    file_name = module_dir / "resources.py"
    with open(file_name, "rt") as file:
        code = file.read()

    # Then
    assert "from flask_restx import Namespace" in code
    assert "ns = Namespace(__name__)" in code


def test_fails_outside_project_dir(tmp_path, monkeypatch):
    # Given
    monkeypatch.chdir(tmp_path)
    runner = CliRunner()

    # When
    result = runner.invoke(create_module, ["my_module"])

    # Then
    assert result.exit_code != 0
    assert "create-module must be executed from project dir" in result.output
