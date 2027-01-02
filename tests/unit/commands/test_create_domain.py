import pytest
from unittest.mock import MagicMock
from click.testing import CliRunner
from pigal_flask.commands import create_domain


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
    result = runner.invoke(create_domain, ["my_domain"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    domain_manager.ensure_in_project.assert_called_with(str(root_dir), "create-domain")


def test_calls_domain_manager_to_create_domain(domain_manager, root_dir):
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(create_domain, ["my_domain"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    domain_manager.create_domain.assert_called_with(
        str(root_dir),
        "my_domain",
        name=None,
        template="basic",
    )


def test_calls_domain_manager_with_name(domain_manager, root_dir):
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(create_domain, ["my_domain", "--name", "MyProject"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    domain_manager.create_domain.assert_called_with(
        str(root_dir),
        "my_domain",
        name="MyProject",
        template="basic",
    )


def test_calls_domain_manager_with_template(domain_manager, root_dir):
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(create_domain, ["my_domain", "--template", "demo"])

    # Then
    print("Output:", result.output)
    print("Exception:", repr(result.exception))
    domain_manager.create_domain.assert_called_with(
        str(root_dir),
        "my_domain",
        name=None,
        template="demo",
    )
