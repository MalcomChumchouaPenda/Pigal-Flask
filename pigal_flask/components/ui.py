import os
import importlib
from flask import Blueprint, current_app, request
from ..mixins import RBACProtectionMixin, NamingMixin


class UITheme(NamingMixin, Blueprint):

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


class UIThemeSolver:

    def __init__(self):
        super().__init__()
        self.default_theme = None


class UIBlueprint(RBACProtectionMixin, NamingMixin, Blueprint):

    def __init__(self, name, import_name, default_theme=None, **kwargs):
        kwargs.setdefault("template_folder", "./templates")
        kwargs.setdefault("url_prefix", self.__generate_prefix(name))
        super().__init__(name, import_name, **kwargs)
        self.default_theme = default_theme
        self.init_protection("ui")

    def __generate_prefix(self, name):
        if name == "home":
            return "/"
        return "/" + self.to_kebab_case(name)


class UINavigation:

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
        self.__create_all_menus()
        self.__build_menu_tree()

    def __create_all_menus(self):
        menus = self.menus
        for entry in self._entries:
            if "url" in entry or "endpoint" in entry:
                continue
            menus[entry["id"]] = {
                "id": entry["id"],
                "label": entry["label"],
                "children": [],
            }

    def __build_menu_tree(self):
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

    @classmethod
    def _find_navigations(cls, app):
        app.logger.debug("looking for navigations...")
        project_dir = os.path.dirname(app.instance_path)
        while "app" in project_dir:
            project_dir = os.path.dirname(project_dir)

        domains_dir = os.path.join(project_dir, "domains")
        if os.path.isdir(domains_dir):
            for module_name in os.listdir(domains_dir):
                if module_name.startswith("_"):
                    continue
                cls.__import_navigation(domains_dir, module_name)

    @classmethod
    def __import_navigation(cls, domains_dir, module_name):
        module_dir = os.path.join(domains_dir, module_name)
        for file_name in ("navigation", "pages"):
            file_path = os.path.join(module_dir, f"{file_name}.py")
            if os.path.isfile(file_path):
                root = f"domains.{module_name}.{file_name}"
                importlib.import_module(root)

    def can_access_url(self, url, user):
        adapter = current_app.url_map.bind("localhost")
        endpoint, _ = adapter.match(url)
        return self.can_access_endpoint(endpoint, user)

    def can_access_endpoint(self, endpoint, user):
        view = current_app.view_functions.get(endpoint)
        api = current_app.extensions["api"]
        security = api.security
        if hasattr(view, "_login_required"):
            return security.is_authenticated(user)
        elif hasattr(view, "_accepted_roles"):
            roles = view._accepted_roles
            return security.has_roles(user, *roles)
        elif hasattr(view, "_accepted_permissions"):
            permissions = view._accepted_permissions
            return security.has_permissions(user, *permissions)
        return True

    def visible_menus(self, nav):
        api = current_app.extensions["api"]
        user = api.security.get_current_user()
        return self.__check_menu(self.menus[nav], user)

    def __check_menu(self, menu, user):
        selected = []
        for child in menu["children"]:
            if "children" in child:
                submenu = self.__check_menu(child, user)
                if len(submenu["children"]) > 0:
                    selected.append(submenu)
            elif child["endpoint"] is not None:
                if self.can_access_endpoint(child["endpoint"], user):
                    selected.append(child)
            elif child["url"] is not None:
                if self.can_access_url(child["url"], user):
                    selected.append(child)
        return {"id": menu["id"], "label": menu["label"], "children": selected}
