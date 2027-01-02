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
#  THEME CREATION
# ------------------------------------------------


@pytest.fixture
def manager():
    return ThemeManager()


@pytest.fixture
def root_dir(tmp_path):
    # Given
    project_dir = tmp_path / "demo"
    themes_dir = project_dir / "themes"
    themes_dir.mkdir(parents=True)
    return project_dir


def test_create_theme_makedir_within_root_dir(manager, root_dir):
    # Given
    manager.makedir = MagicMock()
    themes_dir = root_dir / "themes"

    # When
    manager.create_theme(str(root_dir), "any", "some")

    # Then
    manager.makedir.assert_any_call(str(themes_dir), "theme-some", {"theme_dir": "any"})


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


# ------------------------------------------------
#  THEME CLEANING
# ------------------------------------------------


@pytest.fixture
def theme_dir(root_dir):
    # Given
    theme_dir = root_dir / "themes" / "my_theme"
    theme_dir.mkdir(parents=True)
    (theme_dir / "style.css").write_text("body {}")
    return theme_dir


def test_delete_theme_removes_theme_dir(manager, root_dir, theme_dir):
    # When
    manager.delete_theme(str(root_dir), "my_theme")

    # Then
    assert not theme_dir.exists()


def test_delete_theme_runs_with_backup(manager, root_dir, theme_dir):
    # Given
    backup_dir = root_dir / "backups" / "my_theme"

    # When
    manager.delete_theme(str(root_dir), "my_theme", str(backup_dir))

    # Then
    assert not theme_dir.exists()
    assert backup_dir.exists()
    assert (backup_dir / "style.css").read_text() == "body {}"


def test_delete_theme_fails_for_nonexistent_theme(manager, root_dir):
    # When / Then
    with pytest.raises(FileNotFoundError):
        manager.delete_theme(str(root_dir), "my_theme")


def test_delete_theme_stops_process_is_backup_already_exist(
    manager, root_dir, theme_dir
):
    # Given
    backup_dir = root_dir / "backups" / "my_theme"
    backup_dir.mkdir(parents=True)

    # When / Then
    with pytest.raises(FileExistsError):
        manager.delete_theme(str(root_dir), "my_theme", str(backup_dir))
    assert theme_dir.exists()


def test_delete_theme_preserves_theme_if_backup_fails(
    manager, root_dir, theme_dir, monkeypatch
):
    # Given
    def fail_backup(*args, **kwargs):
        raise OSError("Backup failed")

    backup_dir = root_dir / "backup"
    monkeypatch.setattr("pigal_flask.managers.shutil.copytree", fail_backup)

    # When / Then
    with pytest.raises(OSError, match="Backup failed"):
        manager.delete_theme(str(root_dir), "my_theme", str(backup_dir))
    assert theme_dir.exists()


# ------------------------------------------------
#  THEME EXPORT
# ------------------------------------------------


@pytest.mark.usefixtures("theme_dir")
def test_export_theme_creates_zipfile(manager, root_dir):
    # Given
    output = root_dir / "result" / "my_theme.zip"

    # When
    manager.export_theme(str(root_dir), "my_theme", str(output))

    # Then
    with zipfile.ZipFile(output) as archive:
        assert "my_theme/style.css" in archive.namelist()
        assert archive.read("my_theme/style.css") == b"body {}"


@pytest.mark.usefixtures("theme_dir")
def test_export_theme_runs_with_default_output(manager, root_dir):
    # When
    manager.export_theme(str(root_dir), "my_theme")

    # Then
    assert (root_dir / "my_theme.zip").is_file()


def test_export_theme_fails_for_nonexistent_theme(manager, root_dir):
    # When / Then
    with pytest.raises(FileNotFoundError):
        manager.export_theme(str(root_dir), "my_theme")


@pytest.mark.usefixtures("theme_dir")
def test_export_theme_stops_process_is_ouput_already_exist(manager, root_dir):
    # Given
    output = root_dir / "my_theme.zip"
    output.touch()

    # When / Then
    with pytest.raises(FileExistsError):
        manager.export_theme(str(root_dir), "my_theme", str(output))


# ------------------------------------------------
#  THEME LISTING
# ------------------------------------------------


@pytest.mark.usefixtures("theme_dir")
def test_list_themes_returns_theme_names(manager, root_dir):
    # When
    result = manager.list_themes(str(root_dir))

    # Then
    assert result == ["my_theme"]


@pytest.mark.usefixtures("theme_dir")
def test_list_themes_ignores_files(manager, root_dir):
    # Given
    (root_dir / "readme.md").touch()
    (root_dir / ".defaults").touch()

    # When
    result = manager.list_themes(str(root_dir))

    # Then
    assert result == ["my_theme"]
