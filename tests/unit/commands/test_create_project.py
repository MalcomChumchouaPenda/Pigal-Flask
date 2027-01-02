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


def test_calls_domain_manager_to_ensure_outside_project(project_manager, root_dir):
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(create_project, ["my_project"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    project_manager.ensure_outside_project.assert_called_with(
        str(root_dir), "create-project"
    )


def test_calls_project_manager_to_create_project(project_manager, root_dir):
    # Given
    runner = CliRunner()
    method = project_manager.create_project

    # When
    result = runner.invoke(create_project, ["my_project"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    assert method.call_args[0][0] == str(root_dir)
    assert method.call_args[0][1] == "my_project"
    assert method.call_args[0][2] == "1.0"
    assert method.call_args[1]["name"] is None


@pytest.mark.usefixtures("root_dir")
def test_calls_project_manager_with_version(project_manager):
    # Given
    runner = CliRunner()
    method = project_manager.create_project

    # When
    result = runner.invoke(create_project, ["my_project", "--version", "2.0"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    assert method.call_args[0][2] == "2.0"


@pytest.mark.usefixtures("root_dir")
def test_calls_project_manager_with_name(project_manager):
    # Given
    runner = CliRunner()
    method = project_manager.create_project

    # When
    result = runner.invoke(create_project, ["my_project", "--name", "MyProject"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    assert method.call_args[1]["name"] == "MyProject"


@pytest.mark.usefixtures("root_dir")
def test_calls_project_manager_with_template(project_manager):
    # Given
    runner = CliRunner()
    method = project_manager.create_project

    # When
    result = runner.invoke(create_project, ["my_project", "--template", "any"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    assert method.call_args[1]["template"] == "any"
