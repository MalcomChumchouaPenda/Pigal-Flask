import os
import re
import inspect
import importlib
from pathlib import Path
from flask import Blueprint
from flask_admin import Admin
from flask_restx import Namespace
from .exceptions import InvalidProjectStructure
from .interfaces import RBACProtectionMixin
from .utils import to_import_path, is_public_module


class APINamespace(RBACProtectionMixin, Namespace):

    def __init__(
        self,
        name,
        description=None,
        path=None,
        decorators=None,
        validate=None,
        authorizations=None,
        ordered=False,
        **kwargs,
    ):
        super().__init__(
            name,
            description,
            path,
            decorators,
            validate,
            authorizations,
            ordered,
            **kwargs,
        )
        self.init_rbac_protection()

    def model(self, name, *args, **kwargs):
        prefixed_name = f"{self.name}_{name}"
        return super().model(prefixed_name, *args, **kwargs)


class UIBlueprint(RBACProtectionMixin, Blueprint):

    def __init__(self, name, import_name):
        self.init_rbac_protection()
        super().__init__(
            name,
            import_name,
            template_folder="./templates",
            url_prefix="/" if name == "home" else f"/{name}",
        )


class UINavigation:

    def __init__(self):
        super().__init__()
        self._entries = []
        self.menus = {}

    def add_menu(self, id, label=None, to=None):
        self._entries.append(dict(id=id, label=label, parent=to))

    def add_link(self, id, label=None, to=None, endpoint=None, url=None):
        link = dict(id=id, label=label, parent=to, endpoint=endpoint, url=url)
        self._entries.append(link)

    def build_navigation(self):
        self.add_menu("public_primary_nav")
        self.add_menu("public_secondary_nav")
        self.add_menu("public_utility_nav")
        self.add_menu("public_account_nav")
        self.add_menu("public_legal_nav")
        self.add_menu("public_social_nav")
        self.add_menu("auth_primary_nav")
        self.add_menu("auth_utility_nav")
        self.add_menu("dashboard_primary_nav")
        self.add_menu("dashboard_secondary_nav")
        self.add_menu("dashboard_utility_nav")
        self.add_menu("dashboard_account_nav")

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

        modules_dir = os.path.join(project_dir, "modules")
        if os.path.isdir(modules_dir):
            for module_name in os.listdir(modules_dir):
                if module_name.startswith("_"):
                    continue
                cls.__import_navigation(modules_dir, module_name)

    @classmethod
    def __import_navigation(cls, modules_dir, module_name):
        module_dir = os.path.join(modules_dir, module_name)
        for file_name in ("navigation", "pages"):
            file_path = os.path.join(module_dir, f"{file_name}.py")
            if os.path.isfile(file_path):
                root = f"modules.{module_name}.{file_name}"
                importlib.import_module(root)


class DBAdmin(Admin):

    def init_app(self, app, *args, **kwargs):
        super().init_app(app, *args, **kwargs)
        project_name = app.config["PIGAL_PROJECT_NAME"]
        self.name = f"{project_name} Admin"
