import pytest
from unittest.mock import MagicMock
from click.testing import CliRunner
from pigal_flask.commands import create_module


@pytest.fixture
def module_manager(monkeypatch):
    # Given
    mock_manager = MagicMock()
    monkeypatch.setattr("pigal_flask.commands.module_manager", mock_manager)
    return mock_manager


@pytest.fixture
def project_dir(tmp_path_factory, change_dir):
    # Given
    test_dir = tmp_path_factory.mktemp("test")
    with change_dir(test_dir):
        yield test_dir


def test_calls_module_manager_to_create_module(module_manager, project_dir):
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(create_module, ["my_module"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    module_manager.create_module.assert_called_with(
        str(project_dir),
        "my_module",
        name=None,
        template="basic",
    )


def test_calls_module_manager_with_name(module_manager, project_dir):
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(create_module, ["my_module", "--name", "MyProject"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    module_manager.create_module.assert_called_with(
        str(project_dir),
        "my_module",
        name="MyProject",
        template="basic",
    )


def test_calls_module_manager_with_template(module_manager, project_dir):
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(create_module, ["my_module", "--template", "demo"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    module_manager.create_module.assert_called_with(
        str(project_dir),
        "my_module",
        name=None,
        template="demo",
    )
