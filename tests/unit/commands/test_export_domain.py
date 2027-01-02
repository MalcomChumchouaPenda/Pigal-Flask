import pytest
from unittest.mock import MagicMock
from click.testing import CliRunner
from pigal_flask.commands import export_domain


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
    result = runner.invoke(export_domain, ["my_domain"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    domain_manager.ensure_in_project.assert_called_with(str(root_dir), "export-domain")


def test_calls_domain_manager_to_export_domain(domain_manager, root_dir):
    # Given
    runner = CliRunner()
    method = domain_manager.export_domain

    # When
    result = runner.invoke(export_domain, ["my_domain"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    assert method.call_args[0][0] == str(root_dir)
    assert method.call_args[0][1] == "my_domain"
    assert method.call_args[0][2] is None


@pytest.mark.usefixtures("root_dir")
def test_calls_domain_manager_with_output(domain_manager):
    # Given
    runner = CliRunner()
    method = domain_manager.export_domain

    # When
    result = runner.invoke(export_domain, ["my_domain", "--output", "some.zip"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    assert method.call_args[0][2] == "some.zip"
