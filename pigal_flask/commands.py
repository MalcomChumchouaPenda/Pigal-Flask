import os
import re
import click
import zipfile as zpf
import shutil
from .components import ProjectManager, ModuleManager
from .exceptions import InvalidCommandContext, InvalidThemeFile


template_dir = os.path.dirname(__file__)
project_manager = ProjectManager()
module_manager = ModuleManager()


def to_camel_case(value):
    """Convert a string to CamelCase (PascalCase)."""
    words = re.split(r"[\s_-]+", value.strip())
    return "".join(word[0].upper() + word[1:] for word in words if word)


@click.command("create-project")
@click.argument("directory")
@click.option("-n", "--name", default=None)
@click.option("-v", "--version", default="1.0")
def create_project(directory, name, version):
    """
    Create new project
    """
    root_dir = os.getcwd()
    project_manager.create_project(root_dir, directory, version, name=name)


@click.command("create-module")
@click.argument("directory")
@click.option("-n", "--name", default=None)
@click.option("-t", "--template", default="basic")
def create_module(directory, name, template):
    """Create new module"""
    root_dir = os.getcwd()
    module_manager.create_module(root_dir, directory, name=name, template=template)


@click.command("import-theme")
@click.argument("path")
def import_theme(path):
    """Import new theme"""
    cur_dir = os.getcwd()
    theme_dir = os.path.join(cur_dir, "app", "theme")
    if not os.path.isdir(theme_dir):
        msg = "import-theme must be executed from a project dir"
        raise InvalidCommandContext(msg)

    with zpf.ZipFile(path, "r") as archive:
        for prefix in ("static", "templates/layouts"):
            if not zip_contains(archive, prefix):
                filename = os.path.basename(path)
                msg = f"{filename} has no {prefix} folder"
                raise InvalidThemeFile(msg)

        for name in ("static", "templates"):
            to_clean = os.path.join(theme_dir, name)
            shutil.rmtree(to_clean, ignore_errors=True)
        archive.extractall(theme_dir)


def zip_contains(archive, prefix):
    for name in archive.namelist():
        if name.startswith(prefix):
            return True
