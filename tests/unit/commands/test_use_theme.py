import pytest
from unittest.mock import MagicMock
from click.testing import CliRunner
from pigal_flask.commands import use_theme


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
    result = runner.invoke(use_theme, ["my_theme"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    theme_manager.ensure_in_project.assert_called_with(str(root_dir), "use-theme")


def test_calls_theme_manager_to_use_theme(theme_manager, root_dir):
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(use_theme, ["any"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    theme_manager.use_theme.assert_called_with(str(root_dir), "any")


def test_calls_theme_manager_to_use_theme_with_domain(theme_manager, root_dir):
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(use_theme, ["any", "--domain", "demo"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    theme_manager.use_theme.assert_called_with(str(root_dir), "any", domain_name="demo")
