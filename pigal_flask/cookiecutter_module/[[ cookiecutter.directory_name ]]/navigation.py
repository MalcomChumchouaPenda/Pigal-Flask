from app.extensions import nav


nav.add_link(
    "[[ cookiecutter.directory_name ]]",
    label="[[ cookiecutter.module_name ]]",
    to="public_primary_nav",
    endpoint="[[ cookiecutter.directory_name ]].index",
)

nav.add_link(
    "[[ cookiecutter.directory_name ]]",
    label="[[ cookiecutter.module_name ]]",
    to="dashboard_primary_nav",
    endpoint="[[ cookiecutter.directory_name ]].dashboard",
)
