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
def test_create_theme_with_minimal_args():
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(cli, ["create-theme", "any"])

    # Then
    print("Exception:", repr(result.exception))
    print("Output:", result.output)
    assert result.exit_code == 0
    assert result.output == ""


@pytest.mark.usefixtures("project_dir")
def test_create_theme_with_template():
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(cli, ["create-theme", "any", "--template", "bootstrap"])

    # Then
    print("Exception:", repr(result.exception))
    print("Output:", result.output)
    assert result.exit_code == 0
    assert result.output == ""


@pytest.fixture
def theme_dir(project_dir):
    # Given
    theme_dir = project_dir / "themes" / "fake"
    theme_dir.mkdir(parents=True)
    return theme_dir


@pytest.mark.usefixtures("theme_dir")
def test_delete_theme_with_minimal_args():
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(cli, ["delete-theme", "fake"])

    # Then
    print("Exception:", repr(result.exception))
    print("Output:", result.output)
    assert result.exit_code == 0
    assert result.output == ""


@pytest.mark.usefixtures("theme_dir")
def test_delete_theme_with_template():
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(cli, ["delete-theme", "fake", "--backup", "./foo"])

    # Then
    print("Exception:", repr(result.exception))
    print("Output:", result.output)
    assert result.exit_code == 0
    assert result.output == ""


@pytest.fixture
def theme_dir(project_dir):
    # Given
    theme_dir = project_dir / "themes" / "fake"
    theme_dir.mkdir(parents=True)
    return theme_dir


@pytest.mark.usefixtures("theme_dir")
def test_export_theme_with_minimal_args():
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(cli, ["export-theme", "fake"])

    # Then
    print("Exception:", repr(result.exception))
    print("Output:", result.output)
    assert result.exit_code == 0
    assert result.output == ""


@pytest.mark.usefixtures("theme_dir")
def test_export_theme_with_template():
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(cli, ["export-theme", "fake", "--output", "./foo.zip"])

    # Then
    print("Exception:", repr(result.exception))
    print("Output:", result.output)
    assert result.exit_code == 0
    assert result.output == ""


@pytest.mark.usefixtures("theme_dir")
def test_list_themes_with_available_themes():
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(cli, ["list-themes"])

    # Then
    print("Exception:", repr(result.exception))
    print("Output:", result.output)
    assert result.exit_code == 0
    assert "Available themes:\n" in result.output
    assert "\tfake" in result.output


@pytest.mark.usefixtures("project_dir")
def test_list_themes_with_no_theme():
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(cli, ["list-themes"])

    # Then
    print("Exception:", repr(result.exception))
    print("Output:", result.output)
    assert result.exit_code == 0
    assert "No theme available." in result.output
