import os
import zipfile
import pytest
from click.testing import CliRunner
from pigal_flask.commands import import_theme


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


@pytest.fixture
def theme_zip(tmp_path):
    # Given
    zip_path = tmp_path / "new_theme.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("new/theme.py", "#")
        archive.writestr("new/static/style2.css", "body {}")
        archive.writestr("new/templates/auth.jinja", "<html>new</html>")
    return zip_path


def test_unzip_theme_contents(project_dir, theme_zip):
    # Given
    runner = CliRunner()
    theme_dir = project_dir / "themes/new"

    # When
    runner.invoke(import_theme, [str(theme_zip)])

    # Then
    assert os.path.isfile(theme_dir / "static/style2.css")
    assert os.path.isfile(theme_dir / "templates/auth.jinja")


def test_fails_outside_project_dir(tmp_path, theme_zip, monkeypatch):
    # Given
    monkeypatch.chdir(tmp_path)
    runner = CliRunner()

    # When
    result = runner.invoke(import_theme, [str(theme_zip)])

    # Then
    assert result.exit_code != 0
    assert "import-theme must be executed within project dir" in result.output


def test_fails_if_theme_zip_has_no_static(project_dir):
    # Given
    runner = CliRunner()
    zip_path = project_dir / "bad_theme.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("new/theme.py", "#")
        archive.writestr("new/templates/auth.jinja", "<html>new</html>")

    # When
    result = runner.invoke(import_theme, [str(zip_path)])

    # Then
    assert result.exit_code != 0
    assert "bad_theme.zip has no static folder" in result.output


def test_fails_if_theme_zip_has_no_templates(project_dir):
    # Given
    runner = CliRunner()
    zip_path = project_dir / "bad_theme.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("new/theme.py", "#")
        archive.writestr("new/static/style2.css", "body {}")

    # When
    result = runner.invoke(import_theme, [str(zip_path)])

    # Then
    assert result.exit_code != 0
    assert "bad_theme.zip has no templates folder" in result.output
