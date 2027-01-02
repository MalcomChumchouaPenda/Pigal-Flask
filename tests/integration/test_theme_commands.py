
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
    assert result.exit_code == 0
    assert result.output == ""




@pytest.mark.usefixtures("project_dir")
def test_create_theme_with_template():
    # Given
    runner = CliRunner()

    # When
    result = runner.invoke(cli, ["create-theme", "any", "--template", "bootstrap"])

    # Then
    assert result.exit_code == 0
    assert result.output == ""