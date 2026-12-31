from pigal_flask.components.ui import UITheme


class CustomTheme(UITheme):
    name = "[[ cookiecutter.theme_dir ]]"
    layouts = {
        "auth": "auth.jinja",
        "public": "public.jinja",
        "dashboard": "dashboard.jinja",
    }
