import os
import zipfile
import pytest
from unittest.mock import MagicMock
from pigal_flask.managers import ThemeManager
from pigal_flask.exceptions import InvalidCommandContext, InvalidThemeFile


# ------------------------------------------------
#  HIERARCHY
# ------------------------------------------------


def test_extends_project_checker_mixin():
    # Given
    from pigal_flask.mixins import ProjectCheckerMixin

    # When / Then
    assert issubclass(ThemeManager, ProjectCheckerMixin)


# ------------------------------------------------
#  PROPERTIES
# ------------------------------------------------


@pytest.fixture
def manager():
    return ThemeManager()


# ------------------------------------------------
#  THEME EXTRACTION
# ------------------------------------------------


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


def test_extract_theme_replaces_theme_static(
    manager,
    project_dir,
    theme_dir,
    new_theme_zip,
):
    # When
    manager._extract_theme(str(project_dir), str(new_theme_zip))

    # Then
    assert os.path.isfile(theme_dir / "static/style2.css")
    assert not os.path.isfile(theme_dir / "static/style.css")


def test_extract_theme_replaces_theme_auth_layout(
    manager,
    project_dir,
    theme_dir,
    new_theme_zip,
):
    # When
    file_name = theme_dir / "templates/layouts/auth.jinja"
    manager._extract_theme(str(project_dir), str(new_theme_zip))
    with open(file_name, "rt") as file:
        code = file.read()

    # Then
    assert "<html>new</html>" in code


def test_extract_theme_replaces_theme_macros(
    manager,
    project_dir,
    theme_dir,
    new_theme_zip,
):
    # When
    file_name = theme_dir / "templates/macros.jinja"
    manager._extract_theme(str(project_dir), str(new_theme_zip))
    with open(file_name, "rt") as file:
        code = file.read()

    # Then
    assert "{% macro test2() %}{% endmacro %}" in code


def test_extract_theme_fails_if_theme_zip_has_no_static(manager, project_dir):
    # Given
    zip_path = project_dir / "bad_theme.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("templates/layouts/auth.jinja", "<html>new</html>")
        archive.writestr("templates/macros.jinja", "{% macro test2() %}{% endmacro %}")

    # When / Then
    match_ = "bad_theme.zip has no static folder"
    with pytest.raises(InvalidThemeFile, match=match_):
        manager._extract_theme(str(project_dir), str(zip_path))


def test_extract_theme_fails_if_theme_zip_has_no_layouts(manager, project_dir):
    # Given
    zip_path = project_dir / "bad_theme.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("static/style.css", "body {}")
        archive.writestr("templates/macros.jinja", "{% macro test2() %}{% endmacro %}")

    # When / Then
    match_ = "bad_theme.zip has no templates/layouts folder"
    with pytest.raises(InvalidThemeFile, match=match_):
        manager._extract_theme(str(project_dir), str(zip_path))


# ------------------------------------------------
#  THEME IMPORT
# ------------------------------------------------


@pytest.fixture
def manager_before_creation(manager):
    # Given
    manager.check_project_dir = MagicMock()
    manager._extract_theme = MagicMock()
    return manager


def test_import_theme_checks_root_dir_is_project_dir(manager_before_creation):
    # Given
    manager = manager_before_creation
    manager.check_project_dir.return_value = False
    theme_file = "C:/demos/any.zip"
    root_dir = "C:/demos"

    # When / Then
    match_ = "import-theme must be executed from project dir"
    with pytest.raises(InvalidCommandContext, match=match_):
        manager.import_theme(root_dir, theme_file)


def test_import_theme_extracts_theme(manager_before_creation):
    # Given
    manager = manager_before_creation
    root_dir = "C:/demos"
    theme_file = "C:/demos/any.zip"

    # When
    manager.import_theme(root_dir, theme_file)

    # Then
    manager._extract_theme.assert_called_with(root_dir, theme_file)
