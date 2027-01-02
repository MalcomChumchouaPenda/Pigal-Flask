import pytest
from unittest.mock import MagicMock
from click.testing import CliRunner
from pigal_flask.commands import import_theme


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
    result = runner.invoke(import_theme, ["my_theme"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    theme_manager.ensure_in_project.assert_called_with(str(root_dir), "import-theme")


def test_calls_theme_manager_to_import_theme(theme_manager, root_dir):
    # Given
    runner = CliRunner()
    zip_path = str(root_dir / "new_theme.zip")

    # When
    result = runner.invoke(import_theme, [zip_path])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    theme_manager.import_theme.assert_called_with(str(root_dir), zip_path)
