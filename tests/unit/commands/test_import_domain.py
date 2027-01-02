import pytest
from unittest.mock import MagicMock
from click.testing import CliRunner
from pigal_flask.commands import import_domain


@pytest.fixture
def domain_manager(monkeypatch):
    # Given
    mock_manager = MagicMock()
    monkeypatch.setattr("pigal_flask.commands.domain_manager", mock_manager)
    return mock_manager


@pytest.fixture
def root_dir(tmp_path_factory, change_dir):
    # Given
    test_dir = tmp_path_factory.mktemp("test")
    with change_dir(test_dir):
        yield test_dir


def test_calls_domain_manager_to_ensure_in_project(domain_manager, root_dir):
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(import_domain, ["my_domain"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    domain_manager.ensure_in_project.assert_called_with(str(root_dir), "import-domain")


def test_calls_domain_manager_to_import_domain(domain_manager, root_dir):
    # Given
    runner = CliRunner()
    zip_path = str(root_dir / "new_domain.zip")

    # When
    result = runner.invoke(import_domain, [zip_path])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    domain_manager.import_domain.assert_called_with(str(root_dir), zip_path)
