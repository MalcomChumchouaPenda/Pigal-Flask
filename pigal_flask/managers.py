import os
import sys
import json
import shutil
import zipfile as zpf
from pathlib import Path
from importlib import import_module
from werkzeug.utils import import_string
from .exceptions import InvalidTheme, InvalidDomain
from .mixins import NameProviderMixin, ProjectBuilderMixin, ProjectCheckerMixin


class ProjectManager(NameProviderMixin, ProjectBuilderMixin, ProjectCheckerMixin):

    def create_project(
        self, root_dir, directory, version, name=None, template="instance"
    ):
        domains_dir = os.path.join(root_dir, directory, "domains")
        themes_dir = os.path.join(root_dir, directory, "themes")
        theme_context = {"theme_dir": "base"}
        extra_context = self.create_context(directory, version, name=name)
        self.makedir(root_dir, f"project-{template}", extra_context)
        self.makedir(domains_dir, "domain-auth", extra_context, replace=True)
        self.makedir(domains_dir, "domain-home", extra_context, replace=True)
        self.makedir(themes_dir, "theme-bootstrap", theme_context, replace=True)

    def create_context(self, directory, version, name=None):
        return {
            "project_dir": directory,
            "project_name": name or self.to_camel_case(directory),
            "project_version": version,
        }

    def create_dbuser(self, name, password):
        project_dir = self.project_dir
        if project_dir not in sys.path:
            sys.path.append(project_dir)
        config_module = import_module("app.config")
        config = config_module.Config()
        auth_class = import_string(config.PIGAL_DB_AUTHENTICATION_CLASS)
        auth = auth_class()
        return auth.create_default_user(name, password)


class DomainManager(NameProviderMixin, ProjectBuilderMixin, ProjectCheckerMixin):

    templates_map = {
        "basic": ["domain-ui"],
        "standard": ["domain-db"],
        "api": ["domain-api"],
        "full": ["domain-ui", "domain-db", "domain-api"],
    }

    def create_domain(self, root_dir, directory, name=None, template="basic"):
        domains_dir = os.path.join(root_dir, "domains")
        extra_context = self._create_context(root_dir, directory, name=name)
        for template_name in self.templates_map[template]:
            self.makedir(domains_dir, template_name, extra_context, replace=True)

    def _create_context(self, root_dir, directory, name=None):
        return {
            "module_dir": directory,
            "module_name": name or self.to_camel_case(directory),
            "project_name": os.path.basename(root_dir),
        }

    def import_domain(self, root_dir, domain_file):
        with zpf.ZipFile(domain_file, "r") as archive:
            for required in ("static", "templates"):
                self._assert_zip_contains_folder(archive, required)
            domains_dir = os.path.join(root_dir, "domains")
            archive.extractall(domains_dir)

    @classmethod
    def _assert_zip_contains_folder(cls, archive, required):
        for name in archive.namelist():
            if required in name:
                return
        basename = os.path.basename(archive.filename)
        msg = f"{basename} has no {required} folder"
        raise InvalidDomain(msg)

    def delete_domain(self, root_dir, domain_name, backup=None):
        root_dir = Path(root_dir).resolve()
        domain_dir = self._find_domain_before_remove(root_dir, domain_name)
        if backup is not None:
            self._backup_domain_before_remove(backup, domain_dir)
        shutil.rmtree(domain_dir)

    def _find_domain_before_remove(self, root_dir, domain_name):
        domains_dir = root_dir / "domains"
        if domain_name in (".", ".."):
            raise ValueError("Invalid domain name.")
        # Prevent directory traversal and symlink escapes.
        domain_dir = (domains_dir / domain_name).resolve()
        if domain_dir.parent != domains_dir:
            raise ValueError("Theme must be inside the domains directory.")
        if not domain_dir.is_dir():
            raise FileNotFoundError(f"Theme '{domain_name}' does not exist.")
        return domain_dir

    def _backup_domain_before_remove(self, backup, domain_dir):
        backup = Path(backup).resolve()
        # Prevent recursive copies and accidental deletion of backups.
        if backup == domain_dir or backup in domain_dir.parents:
            raise ValueError("Invalid backup path.")
        if domain_dir in backup.parents:
            raise ValueError("Backup cannot be inside the domain directory.")
        if backup.exists():
            raise FileExistsError(f"Backup path already exists: {backup}")
        try:
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(domain_dir, backup)
        except Exception:
            if backup.exists():
                shutil.rmtree(backup)
            raise

    def export_domain(self, root_dir, domain_name, output=None):
        root_dir = Path(root_dir).resolve()
        domain_dir = self._find_domain_before_export(root_dir, domain_name)
        output = self._prepare_output_path(output, root_dir, domain_name)
        self._compress_domain_files(domain_dir, output)

    def _find_domain_before_export(self, root_dir, domain_name):
        domains_dir = root_dir / "domains"
        if domain_name in (".", ".."):
            raise ValueError("Invalid domain name.")
        domain_dir = (domains_dir / domain_name).resolve()
        if domain_dir.parent != domains_dir:
            raise ValueError("Theme must be inside the domains directory.")
        if not domain_dir.is_dir():
            raise FileNotFoundError(f"Theme '{domain_name}' does not exist.")
        return domain_dir

    def _prepare_output_path(self, output, root_dir, domain_name):
        if output is None:
            output = root_dir / f"{domain_name}.zip"
        output = Path(output).resolve()
        if output.exists():
            raise FileExistsError(f"Output already exists: {output}")
        output.parent.mkdir(parents=True, exist_ok=True)
        return output

    def _compress_domain_files(self, domain_dir, output):
        try:
            with zpf.ZipFile(output, "w", compression=zpf.ZIP_DEFLATED) as archive:
                for filepath in domain_dir.rglob("*"):
                    if filepath.is_symlink():
                        msg = f"Symbolic links are not supported: {filepath}"
                        raise ValueError(msg)
                    if filepath.is_file():
                        arcname = filepath.relative_to(domain_dir.parent)
                        archive.write(filepath, arcname)
        except Exception:
            output.unlink(missing_ok=True)
            raise
        return output

    def list_domains(self, root_dir):
        domains_dir = Path(root_dir) / "domains"
        return sorted(
            path.name
            for path in domains_dir.iterdir()
            if path.is_dir() and not path.is_symlink()
        )


class ThemeManager(ProjectCheckerMixin, ProjectBuilderMixin):

    def create_theme(self, root_dir, directory, template):
        themes_dir = os.path.join(root_dir, "themes")
        extra_context = {"theme_dir": directory}
        self.makedir(themes_dir, f"theme-{template}", extra_context)

    def use_theme(self, root_dir, theme_name, domain_name=None):
        key = "ui" if domain_name is None else domain_name
        data = self._load_defaults(root_dir)
        data[key] = theme_name
        self._save_defaults(root_dir, data)

    def _load_defaults(self, root_dir):
        filepath = os.path.join(root_dir, "themes", ".defaults")
        with open(filepath, "rt") as f:
            data = json.load(f)
        return data

    def _save_defaults(self, root_dir, data):
        filepath = os.path.join(root_dir, "themes", ".defaults")
        with open(filepath, "wt") as f:
            json.dump(data, f)

    def import_theme(self, root_dir, theme_file):
        with zpf.ZipFile(theme_file, "r") as archive:
            self._assert_zip_contains_file(archive, "theme.py")
            for required in ("static", "templates"):
                self._assert_zip_contains_folder(archive, required)
            themes_dir = os.path.join(root_dir, "themes")
            archive.extractall(themes_dir)

    @classmethod
    def _assert_zip_contains_file(cls, archive, required):
        for name in archive.namelist():
            if required in name:
                return
        basename = os.path.basename(archive.filename)
        msg = f"{basename} has no {required} file"
        raise InvalidTheme(msg)

    @classmethod
    def _assert_zip_contains_folder(cls, archive, required):
        for name in archive.namelist():
            if required in name:
                return
        basename = os.path.basename(archive.filename)
        msg = f"{basename} has no {required} folder"
        raise InvalidTheme(msg)

    def delete_theme(self, root_dir, theme_name, backup=None):
        root_dir = Path(root_dir).resolve()
        theme_dir = self._find_theme_before_remove(root_dir, theme_name)
        if backup is not None:
            self._backup_theme_before_remove(backup, theme_dir)
        shutil.rmtree(theme_dir)

    def _find_theme_before_remove(self, root_dir, theme_name):
        themes_dir = root_dir / "themes"
        if theme_name in (".", ".."):
            raise ValueError("Invalid theme name.")
        # Prevent directory traversal and symlink escapes.
        theme_dir = (themes_dir / theme_name).resolve()
        if theme_dir.parent != themes_dir:
            raise ValueError("Theme must be inside the themes directory.")
        if not theme_dir.is_dir():
            raise FileNotFoundError(f"Theme '{theme_name}' does not exist.")
        return theme_dir

    def _backup_theme_before_remove(self, backup, theme_dir):
        backup = Path(backup).resolve()
        # Prevent recursive copies and accidental deletion of backups.
        if backup == theme_dir or backup in theme_dir.parents:
            raise ValueError("Invalid backup path.")
        if theme_dir in backup.parents:
            raise ValueError("Backup cannot be inside the theme directory.")
        if backup.exists():
            raise FileExistsError(f"Backup path already exists: {backup}")
        try:
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(theme_dir, backup)
        except Exception:
            if backup.exists():
                shutil.rmtree(backup)
            raise

    def export_theme(self, root_dir, theme_name, output=None):
        root_dir = Path(root_dir).resolve()
        theme_dir = self._find_theme_before_export(root_dir, theme_name)
        output = self._prepare_output_path(output, root_dir, theme_name)
        self._compress_theme_files(theme_dir, output)

    def _find_theme_before_export(self, root_dir, theme_name):
        themes_dir = root_dir / "themes"
        if theme_name in (".", ".."):
            raise ValueError("Invalid theme name.")
        theme_dir = (themes_dir / theme_name).resolve()
        if theme_dir.parent != themes_dir:
            raise ValueError("Theme must be inside the themes directory.")
        if not theme_dir.is_dir():
            raise FileNotFoundError(f"Theme '{theme_name}' does not exist.")
        return theme_dir

    def _prepare_output_path(self, output, root_dir, theme_name):
        if output is None:
            output = root_dir / f"{theme_name}.zip"
        output = Path(output).resolve()
        if output.exists():
            raise FileExistsError(f"Output already exists: {output}")
        output.parent.mkdir(parents=True, exist_ok=True)
        return output

    def _compress_theme_files(self, theme_dir, output):
        try:
            with zpf.ZipFile(output, "w", compression=zpf.ZIP_DEFLATED) as archive:
                for filepath in theme_dir.rglob("*"):
                    if filepath.is_symlink():
                        msg = f"Symbolic links are not supported: {filepath}"
                        raise ValueError(msg)
                    if filepath.is_file():
                        arcname = filepath.relative_to(theme_dir.parent)
                        archive.write(filepath, arcname)
        except Exception:
            output.unlink(missing_ok=True)
            raise
        return output

    def list_themes(self, root_dir):
        themes_dir = Path(root_dir) / "themes"
        return sorted(
            path.name
            for path in themes_dir.iterdir()
            if path.is_dir() and not path.is_symlink()
        )
