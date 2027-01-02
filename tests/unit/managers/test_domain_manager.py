import os
import pytest
import zipfile
from unittest.mock import MagicMock
from pigal_flask.managers import DomainManager
from pigal_flask.exceptions import InvalidDomain


# ------------------------------------------------
#  HIERARCHY
# ------------------------------------------------


def test_extends_name_provider_mixin():
    # Given
    from pigal_flask.mixins import NameProviderMixin

    # When / Then
    assert issubclass(DomainManager, NameProviderMixin)


def test_extends_project_builder_mixin():
    # Given
    from pigal_flask.mixins import ProjectBuilderMixin

    # When / Then
    assert issubclass(DomainManager, ProjectBuilderMixin)


def test_extends_project_checker_mixin():
    # Given
    from pigal_flask.mixins import ProjectCheckerMixin

    # When / Then
    assert issubclass(DomainManager, ProjectCheckerMixin)


# ------------------------------------------------
#  EXTRA-CONTEXT BUILDING
# ------------------------------------------------


@pytest.fixture
def manager():
    return DomainManager()


def test_create_context_builds_cookiecutter_context(manager):
    # Given
    root_dir = "C:/demos"
    directory = "any"
    name = "Some"

    # Then
    extra_context = manager._create_context(root_dir, directory, name=name)

    # Then
    assert extra_context == {
        "module_dir": directory,
        "module_name": name,
        "project_name": "demos",
    }


def test_create_context_generates_default_name(manager):
    # Given
    root_dir = "C:/demos"
    directory = "any_project"

    # Then
    extra_context = manager._create_context(root_dir, directory)

    # Then
    assert extra_context["module_name"] == "AnyProject"


# ------------------------------------------------
#  DOMAIN CREATION
# ------------------------------------------------


@pytest.fixture
def manager_before_creation(manager):
    # Given
    manager._create_context = MagicMock()
    manager.makedir = MagicMock()
    return manager


def test_create_domain_creates_extra_context(manager_before_creation):
    # Given
    manager = manager_before_creation
    root_dir = "C:/demos"

    # When
    manager.create_domain(root_dir, "any", name="Some")

    # Then
    manager._create_context.assert_called_with(root_dir, "any", name="Some")


@pytest.mark.parametrize(
    "template, expected",
    [
        ("basic", "domain-ui"),
        ("standard", "domain-db"),
        ("api", "domain-api"),
        ("full", "domain-ui"),
        ("full", "domain-db"),
        ("full", "domain-api"),
    ],
)
def test_create_domain_creates_module_dir(manager_before_creation, template, expected):
    # Given
    manager = manager_before_creation
    manager._create_context.return_value = {"x": 0}
    root_dir = os.path.abspath("C:/demos")
    domains_dir = os.path.join(root_dir, "domains")

    # When
    manager.create_domain(root_dir, "any", name="Some", template=template)

    # Then
    manager.makedir.assert_any_call(domains_dir, expected, {"x": 0}, replace=True)


# ------------------------------------------------
#  DOMAIN IMPORT
# ------------------------------------------------


@pytest.fixture
def root_dir(tmp_path, monkeypatch):
    # Given
    project_dir = tmp_path / "fakeproject"
    (project_dir / "domains").mkdir(parents=True)
    monkeypatch.chdir(project_dir)
    return project_dir


@pytest.fixture
def domain_zip(tmp_path):
    # Given
    zip_path = tmp_path / "new_domain_v1.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("new/static/any.css", "body {}")
        archive.writestr("new/templates/any.html", "<html>new</html>")
    return zip_path


def test_import_domain_into_domains_dir(manager, root_dir, domain_zip):
    # Given
    expected_dir = root_dir / "domains/new"

    # When
    manager.import_domain(str(root_dir), str(domain_zip))

    # Then
    assert os.path.isfile(expected_dir / "static/any.css")
    assert os.path.isfile(expected_dir / "templates/any.html")


def test_import_domain_fails_if_domain_zip_has_no_static_dir(manager, root_dir):
    # Given
    zip_path = root_dir / "bad_domain.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("new/templates/any.html", "<html>new</html>")

    # When / Then
    match_ = "bad_domain.zip has no static folder"
    with pytest.raises(InvalidDomain, match=match_):
        manager.import_domain(str(root_dir), str(zip_path))


def test_import_domain_fails_if_domain_zip_has_no_templates_dir(manager, root_dir):
    # Given
    zip_path = root_dir / "bad_domain.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("new/static/any.css", "body {}")

    # When / Then
    match_ = "bad_domain.zip has no templates folder"
    with pytest.raises(InvalidDomain, match=match_):
        manager.import_domain(str(root_dir), str(zip_path))


# ------------------------------------------------
#  DOMAIN CLEANING
# ------------------------------------------------


@pytest.fixture
def domain_dir(root_dir):
    # Given
    domain_dir = root_dir / "domains" / "my_domain"
    domain_dir.mkdir(parents=True)
    (domain_dir / "pages.py").write_text("#")
    return domain_dir


def test_delete_domain_removes_domain_dir(manager, root_dir, domain_dir):
    # When
    manager.delete_domain(str(root_dir), "my_domain")

    # Then
    assert not domain_dir.exists()


def test_delete_domain_runs_with_backup(manager, root_dir, domain_dir):
    # Given
    backup_dir = root_dir / "backups" / "my_domain"

    # When
    manager.delete_domain(str(root_dir), "my_domain", str(backup_dir))

    # Then
    assert not domain_dir.exists()
    assert backup_dir.exists()
    assert (backup_dir / "pages.py").read_text() == "#"


def test_delete_domain_fails_for_nonexistent_domain(manager, root_dir):
    # When / Then
    with pytest.raises(FileNotFoundError):
        manager.delete_domain(str(root_dir), "my_domain")


def test_delete_domain_stops_process_is_backup_already_exist(
    manager, root_dir, domain_dir
):
    # Given
    backup_dir = root_dir / "backups" / "my_domain"
    backup_dir.mkdir(parents=True)

    # When / Then
    with pytest.raises(FileExistsError):
        manager.delete_domain(str(root_dir), "my_domain", str(backup_dir))
    assert domain_dir.exists()


def test_delete_domain_preserves_domain_if_backup_fails(
    manager, root_dir, domain_dir, monkeypatch
):
    # Given
    def fail_backup(*args, **kwargs):
        raise OSError("Backup failed")

    backup_dir = root_dir / "backup"
    monkeypatch.setattr("pigal_flask.managers.shutil.copytree", fail_backup)

    # When / Then
    with pytest.raises(OSError, match="Backup failed"):
        manager.delete_domain(str(root_dir), "my_domain", str(backup_dir))
    assert domain_dir.exists()


# ------------------------------------------------
#  DOMAIN EXPORT
# ------------------------------------------------


@pytest.mark.usefixtures("domain_dir")
def test_export_domain_creates_zipfile(manager, root_dir):
    # Given
    output = root_dir / "result" / "my_domain.zip"

    # When
    manager.export_domain(str(root_dir), "my_domain", str(output))

    # Then
    with zipfile.ZipFile(output) as archive:
        assert "my_domain/pages.py" in archive.namelist()
        assert archive.read("my_domain/pages.py") == b"#"


@pytest.mark.usefixtures("domain_dir")
def test_export_domain_runs_with_default_output(manager, root_dir):
    # When
    manager.export_domain(str(root_dir), "my_domain")

    # Then
    assert (root_dir / "my_domain.zip").is_file()


def test_export_domain_fails_for_nonexistent_domain(manager, root_dir):
    # When / Then
    with pytest.raises(FileNotFoundError):
        manager.export_domain(str(root_dir), "my_domain")


@pytest.mark.usefixtures("domain_dir")
def test_export_domain_stops_process_is_ouput_already_exist(manager, root_dir):
    # Given
    output = root_dir / "my_domain.zip"
    output.touch()

    # When / Then
    with pytest.raises(FileExistsError):
        manager.export_domain(str(root_dir), "my_domain", str(output))


# ------------------------------------------------
#  DOMAIN LISTING
# ------------------------------------------------


@pytest.mark.usefixtures("domain_dir")
def test_list_domains_returns_domain_names(manager, root_dir):
    # When
    result = manager.list_domains(str(root_dir))

    # Then
    assert result == ["my_domain"]


@pytest.mark.usefixtures("domain_dir")
def test_list_domains_ignores_files(manager, root_dir):
    # Given
    (root_dir / "readme.md").touch()
    (root_dir / ".defaults").touch()

    # When
    result = manager.list_domains(str(root_dir))

    # Then
    assert result == ["my_domain"]
