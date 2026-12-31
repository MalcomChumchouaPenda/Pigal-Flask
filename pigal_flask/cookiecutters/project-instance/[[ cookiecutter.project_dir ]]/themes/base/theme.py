from pigal_flask.components.ui import UITheme


class BaseTheme(UITheme):
    name = "base"
    layouts = {
        "auth": "auth.jinja",
        "public": "public.jinja",
        "dashboard": "dashboard.jinja",
    }
