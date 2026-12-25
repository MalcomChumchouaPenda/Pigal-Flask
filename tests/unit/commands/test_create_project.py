import pytest
from unittest.mock import MagicMock
from click.testing import CliRunner
from pigal_flask.commands import create_project


@pytest.fixture
def project_manager(monkeypatch):
    # Given
    mock_manager = MagicMock()
    monkeypatch.setattr("pigal_flask.commands.project_manager", mock_manager)
    return mock_manager


@pytest.fixture
def root_dir(tmp_path_factory, change_dir):
    # Given
    test_dir = tmp_path_factory.mktemp("test")
    with change_dir(test_dir):
        yield test_dir


def test_calls_project_manager_to_create_project(project_manager, root_dir):
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(create_project, ["my_project"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    project_manager.create_project.assert_called_with(
        str(root_dir),
        "my_project",
        "1.0",
        name=None,
    )


def test_calls_project_manager_with_version(project_manager, root_dir):
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(create_project, ["my_project", "--version", "2.0"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    project_manager.create_project.assert_called_with(
        str(root_dir),
        "my_project",
        "2.0",
        name=None,
    )


def test_calls_project_manager_with_name(project_manager, root_dir):
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(create_project, ["my_project", "--name", "MyProject"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    project_manager.create_project.assert_called_with(
        str(root_dir),
        "my_project",
        "1.0",
        name="MyProject",
    )
