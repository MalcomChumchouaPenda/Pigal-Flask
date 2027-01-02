import pytest
from unittest.mock import MagicMock
from click.testing import CliRunner
from pigal_flask.commands import list_themes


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
    result = runner.invoke(list_themes)

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    theme_manager.ensure_in_project.assert_called_with(str(root_dir), "list-themes")


def test_calls_theme_manager_to_list_themes(theme_manager, root_dir):
    # Given
    runner = CliRunner()
    method = theme_manager.list_themes
    method.return_value = []

    # When
    result = runner.invoke(list_themes)

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    assert method.call_args[0][0] == str(root_dir)


@pytest.mark.usefixtures("root_dir")
def test_echo_themes_returned_by_theme_manager(theme_manager):
    # Given
    runner = CliRunner()
    theme_manager.list_themes.return_value = ["fake", "base"]

    # When
    result = runner.invoke(list_themes)

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    assert "Available themes:\n" in result.output
    assert "\tfake" in result.output


@pytest.mark.usefixtures("root_dir")
def test_echo_no_result_from_theme_manager(theme_manager):
    # Given
    runner = CliRunner()
    theme_manager.list_themes.return_value = []

    # When
    result = runner.invoke(list_themes)

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    assert "No theme available." in result.output
