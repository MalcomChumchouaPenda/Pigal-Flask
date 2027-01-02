import pytest
from unittest.mock import MagicMock
from click.testing import CliRunner
from pigal_flask.commands import create_dbuser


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


def test_calls_project_manager_to_ensure_in_project(project_manager, root_dir):
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(create_dbuser, ["demo", "demo"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    project_manager.ensure_in_project.assert_called_with(str(root_dir), "create-dbuser")


def test_sets_project_dir_of_project_manager(project_manager, root_dir):
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(create_dbuser, ["demo", "demo"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    assert project_manager.project_dir == str(root_dir)


@pytest.mark.usefixtures("root_dir")
def test_calls_project_manager_to_create_dbuser(project_manager):
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(create_dbuser, ["demo", "demo"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    project_manager.create_dbuser.assert_called_with("demo", "demo")
