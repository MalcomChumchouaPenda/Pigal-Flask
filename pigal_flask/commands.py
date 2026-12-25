import os
import re
import click
import zipfile as zpf
import shutil

from cookiecutter.main import cookiecutter
from .components import ProjectManager
from .exceptions import InvalidCommandContext, InvalidThemeFile


template_dir = os.path.dirname(__file__)
project_manager = ProjectManager()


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
    _check_command_context()
    cur_dir = os.getcwd()
    modules_dir = os.path.join(cur_dir, "modules")
    extra_context = {
        "module_dir": directory,
        "module_name": name or to_camel_case(directory),
        "project_name": os.path.basename(cur_dir),
    }
    template_name = f"cookiecutter_module_{template}"
    _create_module(modules_dir, "cookiecutter_module", extra_context)
    _create_module(modules_dir, template_name, extra_context)


def _create_module(modules_dir, template_name, extra_context):
    template = os.path.join(template_dir, template_name)
    cookiecutter(
        template,
        no_input=True,
        overwrite_if_exists=True,
        skip_if_file_exists=False,
        output_dir=modules_dir,
        extra_context=extra_context,
    )


def _check_command_context():
    cur_dir = os.getcwd()
    modules_dir = os.path.join(cur_dir, "modules")
    if not os.path.isdir(modules_dir):
        msg = "create-module must be executed from project dir"
        raise InvalidCommandContext(msg)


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
