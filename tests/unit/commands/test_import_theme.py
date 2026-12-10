import os
import zipfile
import pytest
from click.testing import CliRunner
from pigal_flask.commands import import_theme


@pytest.fixture
def project_dir(tmp_path, monkeypatch):
    # Given
    project_dir = tmp_path / "fakeproject"
    (project_dir / "app/theme/static").mkdir(parents=True)
    (project_dir / "app/theme/templates/layouts").mkdir(parents=True)
    monkeypatch.chdir(project_dir)
    return project_dir


@pytest.fixture
def theme_dir(project_dir):
    # Given
    theme_dir = project_dir / "app/theme"
    templates_dir = theme_dir / "templates"
    (theme_dir / "static/style.css").write_text("body {}")
    (templates_dir / "layouts/auth.jinja").write_text("<html>old</html>")
    (templates_dir / "macros.jinja").write_text("{% macro test1() %}{% endmacro %}")
    return theme_dir


@pytest.fixture
def new_theme_zip(tmp_path):
    # Given
    zip_path = tmp_path / "new_theme.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("static/style2.css", "body {}")
        archive.writestr("templates/layouts/auth.jinja", "<html>new</html>")
        archive.writestr("templates/macros.jinja", "{% macro test2() %}{% endmacro %}")
    return zip_path


def test_replace_theme_static(theme_dir, new_theme_zip):
    # Given
    runner = CliRunner()

    # When
    runner.invoke(import_theme, [str(new_theme_zip)])

    # Then
    assert os.path.isfile(theme_dir / "static/style2.css")
    assert not os.path.isfile(theme_dir / "static/style.css")


def test_replace_theme_auth_layout(theme_dir, new_theme_zip):
    # Given
    runner = CliRunner()
    file_name = theme_dir / "templates/layouts/auth.jinja"

    # When
    runner.invoke(import_theme, [str(new_theme_zip)])
    with open(file_name, "rt") as file:
        code = file.read()

    # Then
    assert "<html>new</html>" in code


def test_replace_theme_macros(theme_dir, new_theme_zip):
    # Given
    runner = CliRunner()
    file_name = theme_dir / "templates/macros.jinja"

    # When
    runner.invoke(import_theme, [str(new_theme_zip)])
    with open(file_name, "rt") as file:
        code = file.read()

    # Then
    assert "{% macro test2() %}{% endmacro %}" in code


def test_fails_outside_project_dir(tmp_path, new_theme_zip, monkeypatch):
    # Given
    monkeypatch.chdir(tmp_path)
    runner = CliRunner()

    # When
    result = runner.invoke(import_theme, [str(new_theme_zip)])

    # Then
    assert result.exit_code != 0
    assert "import-theme must be executed from a project dir" in result.output


def test_fails_if_theme_zip_has_no_static(project_dir):
    # Given
    runner = CliRunner()
    zip_path = project_dir / "bad_theme.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("templates/layouts/auth.jinja", "<html>new</html>")
        archive.writestr("templates/macros.jinja", "{% macro test2() %}{% endmacro %}")

    # When
    result = runner.invoke(import_theme, [str(zip_path)])

    # Then
    assert result.exit_code != 0
    assert "bad_theme.zip has no static folder" in result.output


def test_fails_if_theme_zip_has_no_layouts(project_dir):
    # Given
    runner = CliRunner()
    zip_path = project_dir / "bad_theme.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("static/style.css", "body {}")
        archive.writestr("templates/macros.jinja", "{% macro test2() %}{% endmacro %}")

    # When
    result = runner.invoke(import_theme, [str(zip_path)])

    # Then
    assert result.exit_code != 0
    assert "bad_theme.zip has no templates/layouts folder" in result.output
