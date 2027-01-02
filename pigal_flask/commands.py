import os
import click
from .exceptions import InvalidCommandContext
from .managers import ProjectManager, DomainManager, ThemeManager


template_dir = os.path.dirname(__file__)
project_manager = ProjectManager()
domain_manager = DomainManager()
theme_manager = ThemeManager()

# Project commands


@click.command("create-project")
@click.argument("directory")
@click.option("-n", "--name", default=None)
@click.option("-v", "--version", default="1.0")
@click.option("-t", "--template", default="instance")
def create_project(directory, name, version, template):
    """
    Create new project
    """
    root_dir = os.getcwd()
    project_manager.ensure_outside_project(root_dir, "create-project")
    project_manager.create_project(
        root_dir,
        directory,
        version,
        name=name,
        template=template,
    )


@click.command("create-dbuser")
@click.argument("name")
@click.argument("password")
def create_dbuser(name, password):
    """
    Create new project
    """
    root_dir = os.getcwd()
    project_manager.project_dir = root_dir
    project_manager.ensure_in_project(root_dir, "create-dbuser")
    project_manager.create_dbuser(name, password)


#
#  Domain commands
#


@click.command("create-domain")
@click.argument("directory")
@click.option("-n", "--name", default=None)
@click.option("-t", "--template", default="basic")
def create_domain(directory, name, template):
    """Create new module"""
    root_dir = os.getcwd()
    domain_manager.ensure_in_project(root_dir, "create-domain")
    domain_manager.create_domain(root_dir, directory, name=name, template=template)


@click.command("import-domain")
@click.argument("path")
def import_domain(path):
    """Import new domain"""
    root_dir = os.getcwd()
    domain_manager.ensure_in_project(root_dir, "import-domain")
    domain_manager.import_domain(root_dir, path)


@click.command("export-domain")
@click.argument("directory")
@click.option("-o", "--output", default=None)
def export_domain(directory, output):
    """Create new domain"""
    root_dir = os.getcwd()
    domain_manager.ensure_in_project(root_dir, "export-domain")
    domain_manager.export_domain(root_dir, directory, output)


@click.command("delete-domain")
@click.argument("directory")
@click.option("--backup", default=None)
def delete_domain(directory, backup):
    """Create new domain"""
    root_dir = os.getcwd()
    domain_manager.ensure_in_project(root_dir, "delete-domain")
    domain_manager.delete_domain(root_dir, directory, backup)


@click.command("list-domains")
def list_domains():
    """Create new domain"""
    root_dir = os.getcwd()
    domain_manager.ensure_in_project(root_dir, "list-domains")
    domains = domain_manager.list_domains(root_dir)
    if not domains:
        click.echo("No domain available.")
        return
    click.echo("Available domains:\n")
    for domain in domains:
        click.echo(f"\t{domain}")


#
#  Theme commands
#


@click.command("create-theme")
@click.argument("directory")
@click.option("-t", "--template", default="minimal")
def create_theme(directory, template):
    """Create new theme"""
    root_dir = os.getcwd()
    theme_manager.ensure_in_project(root_dir, "create-theme")
    theme_manager.create_theme(root_dir, directory, template)


@click.command("import-theme")
@click.argument("path")
def import_theme(path):
    """Import new theme"""
    root_dir = os.getcwd()
    theme_manager.ensure_in_project(root_dir, "import-theme")
    theme_manager.import_theme(root_dir, path)


@click.command("use-theme")
@click.argument("theme")
@click.option("--domain", default=None)
def use_theme(theme, domain):
    """Use new default theme"""
    root_dir = os.getcwd()
    theme_manager.ensure_in_project(root_dir, "use-theme")
    if domain is None:
        theme_manager.use_theme(root_dir, theme)
        return
    theme_manager.use_theme(root_dir, theme, domain_name=domain)


@click.command("export-theme")
@click.argument("directory")
@click.option("-o", "--output", default=None)
def export_theme(directory, output):
    """Create new theme"""
    root_dir = os.getcwd()
    theme_manager.ensure_in_project(root_dir, "export-theme")
    theme_manager.export_theme(root_dir, directory, output)


@click.command("delete-theme")
@click.argument("directory")
@click.option("--backup", default=None)
def delete_theme(directory, backup):
    """Create new theme"""
    root_dir = os.getcwd()
    theme_manager.ensure_in_project(root_dir, "delete-theme")
    theme_manager.delete_theme(root_dir, directory, backup)


@click.command("list-themes")
def list_themes():
    """Create new theme"""
    root_dir = os.getcwd()
    theme_manager.ensure_in_project(root_dir, "list-themes")
    themes = theme_manager.list_themes(root_dir)
    if not themes:
        click.echo("No theme available.")
        return
    click.echo("Available themes:\n")
    for theme in themes:
        click.echo(f"\t{theme}")
