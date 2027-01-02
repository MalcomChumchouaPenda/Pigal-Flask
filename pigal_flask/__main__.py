import click
from . import commands


@click.group()
def cli():
    """Pigal command group"""


cli.add_command(commands.create_project)
cli.add_command(commands.create_dbuser)

cli.add_command(commands.create_domain)
cli.add_command(commands.import_domain)
cli.add_command(commands.export_domain)
cli.add_command(commands.delete_domain)
cli.add_command(commands.list_domains)


cli.add_command(commands.create_theme)
cli.add_command(commands.import_theme)
cli.add_command(commands.use_theme)
cli.add_command(commands.export_theme)
cli.add_command(commands.delete_theme)
cli.add_command(commands.list_themes)
