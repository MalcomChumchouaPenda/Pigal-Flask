from app.extensions import nav


nav.add_link(
    "[[ cookiecutter.module_name ]]",
    label="[[ cookiecutter.module_name ]]",
    to="public_primary_nav",
    endpoint="[[ cookiecutter.module_name ]].index",
)

nav.add_link(
    "[[ cookiecutter.module_name ]]",
    label="[[ cookiecutter.module_name ]]",
    to="dashboard_primary_nav",
    endpoint="[[ cookiecutter.module_name ]].dashboard",
)
