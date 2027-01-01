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
    (project_dir / "themes/base").mkdir(parents=True)
    monkeypatch.chdir(project_dir)
    return project_dir


@pytest.fixture
def theme_zip(tmp_path):
    # Given
    zip_path = tmp_path / "new_theme_v1.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("new/theme.py", "#")
        archive.writestr("new/static/any.css", "body {}")
        archive.writestr("new/templates/any.html", "<html>new</html>")
    return zip_path


def test_extract_theme_into_themes_dir(manager, project_dir, theme_zip):
    # Given
    expected_dir = project_dir / "themes/new"

    # When
    manager._extract_theme(str(project_dir), str(theme_zip))

    # Then
    assert os.path.isfile(expected_dir / "theme.py")
    assert os.path.isfile(expected_dir / "static/any.css")
    assert os.path.isfile(expected_dir / "templates/any.html")


def test_extract_theme_fails_if_theme_zip_has_no_theme_file(manager, project_dir):
    # Given
    zip_path = project_dir / "bad_theme.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("new/static/any.css", "body {}")
        archive.writestr("new/templates/any.html", "<html>new</html>")

    # When / Then
    match_ = "bad_theme.zip has no theme.py file"
    with pytest.raises(InvalidThemeFile, match=match_):
        manager._extract_theme(str(project_dir), str(zip_path))


def test_extract_theme_fails_if_theme_zip_has_no_static_dir(manager, project_dir):
    # Given
    zip_path = project_dir / "bad_theme.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("new/theme.py", "#")
        archive.writestr("new/templates/any.html", "<html>new</html>")

    # When / Then
    match_ = "bad_theme.zip has no static folder"
    with pytest.raises(InvalidThemeFile, match=match_):
        manager._extract_theme(str(project_dir), str(zip_path))


def test_extract_theme_fails_if_theme_zip_has_no_templates_dir(manager, project_dir):
    # Given
    zip_path = project_dir / "bad_theme.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("new/theme.py", "#")
        archive.writestr("new/static/any.css", "body {}")

    # When / Then
    match_ = "bad_theme.zip has no templates folder"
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
