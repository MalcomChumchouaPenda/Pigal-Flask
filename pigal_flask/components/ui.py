import os
import json
from flask import Blueprint, current_app, request
from ..mixins import RBACAccessControllerMixin, NameProviderMixin, ProjectLoaderMixin


class UITheme(NameProviderMixin, Blueprint):

    name = None
    layouts = {}

    def __init__(self):
        super().__init__(
            self.name,
            self.__module__,
            template_folder="templates",
            static_folder="static",
            url_prefix="/_themes/" + self.to_kebab_case(self.name),
        )


class UIThemeSolver(ProjectLoaderMixin):

    def __init__(self):
        super().__init__()
        self.default_themes = {}
        self.available_layouts = {}

    def load_default_themes(self):
        filepath = os.path.join(self.project_dir, "themes", ".defaults")
        with open(filepath, "r") as f:
            data = json.load(f)
            print(data)
        data.update(self.default_themes)
        self.default_themes = data

    def init_app(self, app):
        self.init_project_dir(app)
        self.load_default_themes()
        available = self.available_layouts
        for theme_cls in self.find_subclasses("themes.*/theme", UITheme):
            app.register_blueprint(theme_cls())
            app.logger.info(f"Register ui themes: {theme_cls.name}")
            theme_name = theme_cls.name
            for layout_name, file_name in theme_cls.layouts.items():
                key = f"{theme_name}.{layout_name}"
                available[key] = f"{theme_name}/{file_name}"

    def layout(self, name, theme=None):
        available = self.available_layouts
        specific_layout = available.get(f"{theme}.{name}")
        if specific_layout:
            return specific_layout

        theme = self.default_themes.get(request.blueprint)
        if theme is not None:
            domain_layout = available.get(f"{theme}.{name}")
            if domain_layout:
                return domain_layout

        theme = self.default_themes["ui"]
        project_layout = available.get(f"{theme}.{name}")
        return project_layout


class UIBlueprint(RBACAccessControllerMixin, NameProviderMixin, Blueprint):

    def __init__(self, name, import_name, default_theme=None, **kwargs):
        kwargs.setdefault("template_folder", "./templates")
        kwargs.setdefault("url_prefix", self._generate_prefix(name))
        super().__init__(name, import_name, **kwargs)
        self.default_theme = default_theme
        self.init_protection("ui")

    def _generate_prefix(self, name):
        if name == "home":
            return "/"
        return "/" + self.to_kebab_case(name)


class UINavigation(ProjectLoaderMixin):

    def __init__(self):
        super().__init__()
        self._entries = []
        self.menus = {}

    def add_nav(self, id):
        self._entries.append(dict(id=id, label=None, parent=None))

    def add_menu(self, id, to, label=None):
        self._entries.append(dict(id=id, label=label, parent=to))

    def add_link(self, id, to, label=None, endpoint=None, url=None):
        link = dict(id=id, label=label, parent=to, endpoint=endpoint, url=url)
        self._entries.append(link)

    def init_app(self, app):
        self.init_project_dir(app)
        self.load_domain_modules("domains.*/navigation")
        self.build_navigation()
        self.build_menus()

    def build_navigation(self):
        self.add_nav("public_primary_nav")
        self.add_nav("public_secondary_nav")
        self.add_nav("public_utility_nav")
        self.add_nav("public_account_nav")
        self.add_nav("public_legal_nav")
        self.add_nav("public_social_nav")
        self.add_nav("auth_primary_nav")
        self.add_nav("auth_utility_nav")
        self.add_nav("dashboard_primary_nav")
        self.add_nav("dashboard_secondary_nav")
        self.add_nav("dashboard_utility_nav")
        self.add_nav("dashboard_account_nav")

    def build_menus(self):
        self._create_all_menus()
        self._build_menu_tree()

    def _create_all_menus(self):
        menus = self.menus
        for entry in self._entries:
            if "url" in entry or "endpoint" in entry:
                continue
            menus[entry["id"]] = {
                "id": entry["id"],
                "label": entry["label"],
                "children": [],
            }

    def _build_menu_tree(self):
        menus = self.menus
        for entry in self._entries:
            child_id = entry["id"]
            parent_id = entry.pop("parent")
            if parent_id is not None:
                if "url" in entry or "endpoint" in entry:
                    child = entry.copy()
                else:
                    child = menus[child_id]
                parent = menus[parent_id]
                parent["children"].append(child)

    def can_access_url(self, url, user):
        adapter = current_app.url_map.bind("localhost")
        endpoint, _ = adapter.match(url)
        return self.can_access_endpoint(endpoint, user)

    def can_access_endpoint(self, endpoint, user):
        view = current_app.view_functions.get(endpoint)
        api = current_app.extensions["api"]
        authentication = api.authentication
        authorization = api.authorization
        if hasattr(view, "_login_required"):
            return authentication.is_authenticated(user)
        elif hasattr(view, "_accepted_roles"):
            roles = view._accepted_roles
            return authorization.has_roles(user, *roles)
        elif hasattr(view, "_accepted_permissions"):
            permissions = view._accepted_permissions
            return authorization.has_permissions(user, *permissions)
        return True

    def visible_menus(self, nav):
        api = current_app.extensions["api"]
        user = api.authentication.get_current_user()
        return self._check_menu(self.menus[nav], user)

    def _check_menu(self, menu, user):
        selected = []
        for child in menu["children"]:
            if "children" in child:
                submenu = self._check_menu(child, user)
                if len(submenu["children"]) > 0:
                    selected.append(submenu)
            elif child["endpoint"] is not None:
                if self.can_access_endpoint(child["endpoint"], user):
                    selected.append(child)
            elif child["url"] is not None:
                if self.can_access_url(child["url"], user):
                    selected.append(child)
        return {"id": menu["id"], "label": menu["label"], "children": selected}
