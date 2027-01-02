import pytest
from unittest.mock import MagicMock
from click.testing import CliRunner
from pigal_flask.commands import list_domains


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
    result = runner.invoke(list_domains)

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    domain_manager.ensure_in_project.assert_called_with(str(root_dir), "list-domains")


def test_calls_domain_manager_to_list_domains(domain_manager, root_dir):
    # Given
    runner = CliRunner()
    method = domain_manager.list_domains
    method.return_value = []

    # When
    result = runner.invoke(list_domains)

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    assert method.call_args[0][0] == str(root_dir)


@pytest.mark.usefixtures("root_dir")
def test_echo_domains_returned_by_domain_manager(domain_manager):
    # Given
    runner = CliRunner()
    domain_manager.list_domains.return_value = ["fake", "base"]

    # When
    result = runner.invoke(list_domains)

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    assert "Available domains:\n" in result.output
    assert "\tfake" in result.output


@pytest.mark.usefixtures("root_dir")
def test_echo_no_result_from_domain_manager(domain_manager):
    # Given
    runner = CliRunner()
    domain_manager.list_domains.return_value = []

    # When
    result = runner.invoke(list_domains)

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    assert "No domain available." in result.output
