from app.extensions import nav


nav.add_link(
    "[[ cookiecutter.module_dir ]]",
    label="[[ cookiecutter.module_name ]]",
    to="public_primary_nav",
    endpoint="[[ cookiecutter.module_dir ]].index",
)
