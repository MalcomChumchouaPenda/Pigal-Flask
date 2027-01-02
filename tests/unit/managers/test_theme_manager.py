import os
import zipfile
import pytest
from unittest.mock import MagicMock
from pigal_flask.managers import ThemeManager
from pigal_flask.exceptions import InvalidCommandContext, InvalidTheme


# ------------------------------------------------
#  HIERARCHY
# ------------------------------------------------


def test_extends_project_checker_mixin():
    # Given
    from pigal_flask.mixins import ProjectCheckerMixin

    # When / Then
    assert issubclass(ThemeManager, ProjectCheckerMixin)


def test_extends_project_builder_mixin():
    # Given
    from pigal_flask.mixins import ProjectBuilderMixin

    # When / Then
    assert issubclass(ThemeManager, ProjectBuilderMixin)


# ------------------------------------------------
#  PROPERTIES
# ------------------------------------------------


@pytest.fixture
def manager():
    return ThemeManager()


# ------------------------------------------------
#  THEME CREATION
# ------------------------------------------------



def test_create_theme_makedir_within_root_dir(manager):
    # Given
    manager.makedir = MagicMock()
    root_dir = os.path.abspath("C:/demos")
    themes_dir = os.path.join(root_dir, "themes")

    # When
    manager.create_theme(root_dir, "any", "some")

    # Then
    manager.makedir.assert_any_call(themes_dir, "theme-some", {"theme_dir": "any"})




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
    with pytest.raises(InvalidTheme, match=match_):
        manager._extract_theme(str(project_dir), str(zip_path))


def test_extract_theme_fails_if_theme_zip_has_no_static_dir(manager, project_dir):
    # Given
    zip_path = project_dir / "bad_theme.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("new/theme.py", "#")
        archive.writestr("new/templates/any.html", "<html>new</html>")

    # When / Then
    match_ = "bad_theme.zip has no static folder"
    with pytest.raises(InvalidTheme, match=match_):
        manager._extract_theme(str(project_dir), str(zip_path))


def test_extract_theme_fails_if_theme_zip_has_no_templates_dir(manager, project_dir):
    # Given
    zip_path = project_dir / "bad_theme.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("new/theme.py", "#")
        archive.writestr("new/static/any.css", "body {}")

    # When / Then
    match_ = "bad_theme.zip has no templates folder"
    with pytest.raises(InvalidTheme, match=match_):
        manager._extract_theme(str(project_dir), str(zip_path))


# ------------------------------------------------
#  THEME IMPORT
# ------------------------------------------------


@pytest.fixture
def manager_before_import(manager):
    # Given
    manager.check_project_dir = MagicMock()
    manager._extract_theme = MagicMock()
    return manager


def test_import_theme_checks_root_dir_is_project_dir(manager_before_import):
    # Given
    manager = manager_before_import
    manager.check_project_dir.return_value = False
    theme_file = "C:/demos/any.zip"
    root_dir = "C:/demos"

    # When / Then
    match_ = "import-theme must be executed from project dir"
    with pytest.raises(InvalidCommandContext, match=match_):
        manager.import_theme(root_dir, theme_file)


def test_import_theme_extracts_theme(manager_before_import):
    # Given
    manager = manager_before_import
    root_dir = "C:/demos"
    theme_file = "C:/demos/any.zip"

    # When
    manager.import_theme(root_dir, theme_file)

    # Then
    manager._extract_theme.assert_called_with(root_dir, theme_file)


# ------------------------------------------------
#  THEME SETTERS
# ------------------------------------------------


@pytest.fixture
def manager_before_use(manager, project_dir):
    # Given
    (project_dir / "themes/.defaults").write_text("{}")
    manager.check_project_dir = MagicMock()
    return manager


def test_use_theme_checks_root_dir_is_project_dir(manager_before_use):
    # Given
    manager = manager_before_use
    manager.check_project_dir.return_value = False
    root_dir = "C:/demos"

    # When / Then
    match_ = "use-theme must be executed from project dir"
    with pytest.raises(InvalidCommandContext, match=match_):
        manager.use_theme(root_dir, "any")


def test_use_theme_save_new_defaults(manager_before_use, project_dir):
    # Given
    manager = manager_before_use
    root_dir = str(project_dir)
    defaults = project_dir / "themes/.defaults"

    # When
    manager.use_theme(root_dir, "any")

    # Then
    assert '"ui": "any"' in defaults.read_text()


def test_use_theme_save_update_defaults(manager_before_use, project_dir):
    # Given
    manager = manager_before_use
    root_dir = str(project_dir)
    defaults = project_dir / "themes/.defaults"
    defaults.write_text('{ "ui": "base" }')

    # When
    manager.use_theme(root_dir, "any")

    # Then
    assert '"ui": "any"' in defaults.read_text()


def test_use_theme_stores_with_domain_name(manager_before_use, project_dir):
    # Given
    manager = manager_before_use
    root_dir = str(project_dir)
    defaults = project_dir / "themes/.defaults"
    defaults.write_text('{ "ui": "base" }')

    # When
    manager.use_theme(root_dir, "any", domain_name="demo")

    # Then
    assert '"demo": "any"' in defaults.read_text()
