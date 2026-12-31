import os
import shutil
import zipfile as zpf
from cookiecutter.main import cookiecutter
from .exceptions import InvalidCommandContext, InvalidThemeFile
from .mixins import NamingMixin, CookiecutterMixin


class ProjectManager(NamingMixin, CookiecutterMixin):

    def create_project(
        self,
        root_dir,
        directory,
        version,
        name=None,
        template="instance",
    ):
        domains_dir = os.path.join(root_dir, directory, "domains")
        themes_dir = os.path.join(root_dir, directory, "themes")
        theme_context = {"theme_dir": "base"}
        extra_context = self.create_context(directory, version, name=name)
        self.makedir(root_dir, f"project-{template}", extra_context)
        self.makedir(domains_dir, "auth", extra_context, replace=True)
        self.makedir(domains_dir, "home", extra_context, replace=True)
        self.makedir(themes_dir, "theme-bootstrap", theme_context, replace=True)

    def create_context(self, directory, version, name=None):
        return {
            "project_dir": directory,
            "project_name": name or self.to_camel_case(directory),
            "project_version": version,
        }


class DomainManager(NamingMixin, CookiecutterMixin):

    templates_map = {
        "basic": ["ui"],
        "standard": ["db"],
        "api": ["api"],
        "full": ["ui", "db", "api"],
    }

    def create_domain(self, root_dir, directory, name=None, template="basic"):
        self._check_root_dir(root_dir)
        domains_dir = os.path.join(root_dir, "domains")
        extra_context = self._create_context(root_dir, directory, name=name)
        for template_name in self.templates_map[template]:
            self.makedir(domains_dir, template_name, extra_context, replace=True)

    def _check_root_dir(self, root_dir):
        domains_dir = os.path.join(root_dir, "domains")
        if not os.path.isdir(domains_dir):
            msg = "create-domain must be executed from project dir"
            raise InvalidCommandContext(msg)

    def _create_context(self, root_dir, directory, name=None):
        return {
            "module_dir": directory,
            "module_name": name or self.to_camel_case(directory),
            "project_name": os.path.basename(root_dir),
        }


class ThemeManager:

    def import_theme(self, root_dir, theme_file):
        self._check_root_dir(root_dir)
        self._extract_theme(root_dir, theme_file)

    def _check_root_dir(self, root_dir):
        theme_dir = os.path.join(root_dir, "app", "theme")
        if not os.path.isdir(theme_dir):
            msg = "import-theme must be executed from project dir"
            raise InvalidCommandContext(msg)

    def _extract_theme(self, root_dir, theme_file):
        with zpf.ZipFile(theme_file, "r") as archive:
            for prefix in ("static", "templates/layouts"):
                if not self._zip_contains(archive, prefix):
                    filename = os.path.basename(theme_file)
                    msg = f"{filename} has no {prefix} folder"
                    raise InvalidThemeFile(msg)

            theme_dir = os.path.join(root_dir, "app", "theme")
            for name in ("static", "templates"):
                to_clean = os.path.join(theme_dir, name)
                shutil.rmtree(to_clean, ignore_errors=True)
            archive.extractall(theme_dir)

    @classmethod
    def _zip_contains(cls, archive, prefix):
        for name in archive.namelist():
            print(name)
            if name.startswith(prefix):
                return True
