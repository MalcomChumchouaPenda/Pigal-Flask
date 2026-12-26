import os
import re
import shutil
import zipfile as zpf
from cookiecutter.main import cookiecutter
from .exceptions import InvalidCommandContext, InvalidThemeFile


def to_camel_case(value):
    """Convert a string to CamelCase (PascalCase)."""
    words = re.split(r"[\s_-]+", value.strip())
    return "".join(word[0].upper() + word[1:] for word in words if word)


class ProjectManager:

    def __init__(self):
        super().__init__()
        self.templates_dir = os.path.dirname(__file__)

    def create_project(self, root_dir, directory, version, name=None):
        modules_dir = os.path.join(root_dir, directory, "modules")
        extra_context = self._create_extra_context(directory, version, name=name)
        self._create_project_dir(root_dir, extra_context)
        self._create_module_dir(modules_dir, "cookiecutter_auth", extra_context)
        self._create_module_dir(modules_dir, "cookiecutter_home", extra_context)

    def _create_extra_context(self, directory, version, name=None):
        return {
            "project_dir": directory,
            "project_name": name or to_camel_case(directory),
            "project_version": version,
        }

    def _create_project_dir(self, root_dir, extra_context):
        template = os.path.join(self.templates_dir, "cookiecutter_project")
        cookiecutter(
            template,
            no_input=True,
            output_dir=root_dir,
            extra_context=extra_context,
        )

    def _create_module_dir(self, modules_dir, template_name, extra_context):
        template = os.path.join(self.templates_dir, template_name)
        cookiecutter(
            template,
            no_input=True,
            overwrite_if_exists=True,
            skip_if_file_exists=False,
            output_dir=modules_dir,
            extra_context=extra_context,
        )


class ModuleManager:

    templates_map = {
        "basic": ["cookiecutter_ui"],
        "standard": ["cookiecutter_db"],
        "api": ["cookiecutter_api"],
        "full": ["cookiecutter_ui", "cookiecutter_db", "cookiecutter_api"],
    }

    def __init__(self):
        super().__init__()
        self.templates_dir = os.path.dirname(__file__)

    def create_module(self, root_dir, directory, name=None, template="basic"):
        self._check_root_dir(root_dir)
        modules_dir = os.path.join(root_dir, "modules")
        extra_context = self._create_extra_context(root_dir, directory, name=name)
        for cookiecutter_name in self.templates_map[template]:
            self._create_module_dir(modules_dir, cookiecutter_name, extra_context)

    def _check_root_dir(self, root_dir):
        modules_dir = os.path.join(root_dir, "modules")
        if not os.path.isdir(modules_dir):
            msg = "create-module must be executed from project dir"
            raise InvalidCommandContext(msg)

    def _create_extra_context(self, root_dir, directory, name=None):
        return {
            "module_dir": directory,
            "module_name": name or to_camel_case(directory),
            "project_name": os.path.basename(root_dir),
        }

    def _create_module_dir(self, modules_dir, template_name, extra_context):
        template = os.path.join(self.templates_dir, template_name)
        cookiecutter(
            template,
            no_input=True,
            overwrite_if_exists=True,
            skip_if_file_exists=False,
            output_dir=modules_dir,
            extra_context=extra_context,
        )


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
