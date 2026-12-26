import os
import click
from .components import ProjectManager, ModuleManager, ThemeManager


template_dir = os.path.dirname(__file__)
project_manager = ProjectManager()
module_manager = ModuleManager()
theme_manager = ThemeManager()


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
    root_dir = os.getcwd()
    theme_manager.import_theme(root_dir, path)
