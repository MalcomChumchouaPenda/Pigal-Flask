import pytest
from click.testing import CliRunner
from pigal_flask.__main__ import cli


@pytest.fixture
def project_dir(tmp_path, monkeypatch):
    # Given
    project_dir = tmp_path / "fakeproject"
    (project_dir / "app").mkdir(parents=True)
    (project_dir / "domains/home").mkdir(parents=True)
    (project_dir / "domains/auth").mkdir(parents=True)
    (project_dir / "themes").mkdir()
    monkeypatch.chdir(project_dir)
    return project_dir


@pytest.mark.usefixtures("project_dir")
def test_create_domain_with_minimal_args():
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(cli, ["create-domain", "any"])

    # Then
    print("Exception:", repr(result.exception))
    print("Output:", result.output)
    assert result.exit_code == 0
    assert result.output == ""


@pytest.mark.usefixtures("project_dir")
def test_create_domain_with_template():
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(cli, ["create-domain", "any", "--template", "standard"])

    # Then
    print("Exception:", repr(result.exception))
    print("Output:", result.output)
    assert result.exit_code == 0
    assert result.output == ""


@pytest.fixture
def domain_dir(project_dir):
    # Given
    domain_dir = project_dir / "domains" / "fake"
    domain_dir.mkdir(parents=True)
    return domain_dir


@pytest.mark.usefixtures("domain_dir")
def test_delete_domain_with_minimal_args():
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(cli, ["delete-domain", "fake"])

    # Then
    print("Exception:", repr(result.exception))
    print("Output:", result.output)
    assert result.exit_code == 0
    assert result.output == ""


@pytest.mark.usefixtures("domain_dir")
def test_delete_domain_with_template():
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(cli, ["delete-domain", "fake", "--backup", "./foo"])

    # Then
    print("Exception:", repr(result.exception))
    print("Output:", result.output)
    assert result.exit_code == 0
    assert result.output == ""


@pytest.fixture
def domain_dir(project_dir):
    # Given
    domain_dir = project_dir / "domains" / "fake"
    domain_dir.mkdir(parents=True)
    return domain_dir


@pytest.mark.usefixtures("domain_dir")
def test_export_domain_with_minimal_args():
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(cli, ["export-domain", "fake"])

    # Then
    print("Exception:", repr(result.exception))
    print("Output:", result.output)
    assert result.exit_code == 0
    assert result.output == ""


@pytest.mark.usefixtures("domain_dir")
def test_export_domain_with_template():
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(cli, ["export-domain", "fake", "--output", "./foo.zip"])

    # Then
    print("Exception:", repr(result.exception))
    print("Output:", result.output)
    assert result.exit_code == 0
    assert result.output == ""


@pytest.mark.usefixtures("domain_dir")
def test_list_domains_with_available_domains():
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(cli, ["list-domains"])

    # Then
    print("Exception:", repr(result.exception))
    print("Output:", result.output)
    assert result.exit_code == 0
    assert "Available domains:\n" in result.output
    assert "\tfake" in result.output


