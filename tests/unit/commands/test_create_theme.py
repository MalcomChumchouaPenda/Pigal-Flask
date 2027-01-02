import pytest
from unittest.mock import MagicMock
from click.testing import CliRunner
from pigal_flask.commands import create_theme


@pytest.fixture
def theme_manager(monkeypatch):
    # Given
    mock_manager = MagicMock()
    monkeypatch.setattr("pigal_flask.commands.theme_manager", mock_manager)
    return mock_manager


@pytest.fixture
def root_dir(tmp_path_factory, change_dir):
    # Given
    test_dir = tmp_path_factory.mktemp("test")
    with change_dir(test_dir):
        yield test_dir


def test_calls_theme_manager_to_ensure_in_project(theme_manager, root_dir):
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(create_theme, ["my_theme"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    theme_manager.ensure_in_project.assert_called_with(str(root_dir), "create-theme")


def test_calls_theme_manager_to_create_theme(theme_manager, root_dir):
    # Given
    runner = CliRunner()
    method = theme_manager.create_theme

    # When
    result = runner.invoke(create_theme, ["my_theme"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    assert method.call_args[0][0] == str(root_dir)
    assert method.call_args[0][1] == "my_theme"
    assert method.call_args[0][2] == "minimal"


@pytest.mark.usefixtures("root_dir")
def test_calls_theme_manager_with_version(theme_manager):
    # Given
    runner = CliRunner()
    method = theme_manager.create_theme

    # When
    result = runner.invoke(create_theme, ["my_theme", "--template", "some"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    assert method.call_args[0][2] == "some"
