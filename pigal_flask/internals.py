import os
import re
import inspect
import importlib
from functools import wraps
from flask import Blueprint
from flask_admin import Admin
from flask_restx import Namespace
from .exceptions import InvalidProjectConfig, InvalidProjectStructure
from .interfaces import RBACMixin


class CoreRegistry:

    def __init__(self, filename):
        super().__init__()
        self.project_dir = self._find_project_dir(filename)

    def _find_project_dir(self, filename):
        project_dir = os.path.dirname(filename)
        while "app" in project_dir:
            project_dir = os.path.dirname(project_dir)
        return project_dir

    def load_files(self, pattern):
        module_names = self._find_modules_names(pattern)
        for module_name in module_names:
            importlib.import_module(module_name)

    def find_instances(self, pattern, target_cls):
        module_names = self._find_modules_names(pattern)
        found_instances = []
        for module_name in module_names:
            module = importlib.import_module(module_name)
            for attr in vars(module).values():
                if isinstance(attr, target_cls):
                    found_instances.append(attr)
        return found_instances

    def find_subclasses(self, pattern, target_cls):
        module_names = self._find_modules_names(pattern)
        found_classes = []
        for module_name in module_names:
            module = importlib.import_module(module_name)
            for attr in vars(module).values():
                if inspect.isclass(attr) and issubclass(attr, target_cls):
                    if attr is target_cls:
                        continue
                    found_classes.append(attr)
        return found_classes

    def _find_modules_names(self, pattern):
        modules_dir = os.path.join(self.project_dir, "modules")
        found_names = []
        if os.path.isdir(modules_dir):
            for module_name in os.listdir(modules_dir):
                if module_name.startswith("_"):
                    continue
                module_dir = os.path.join(modules_dir, module_name)
                file_path1 = os.path.isfile(os.path.join(module_dir, f"{pattern}.py"))
                file_path2 = os.path.isfile(
                    os.path.join(module_dir, pattern, "__init__.py")
                )
                if os.path.isfile(file_path1) or os.path.isfile(file_path2):
                    found_names.append(f"modules.{module_name}.{pattern}")
        return found_names


class APINamespace(Namespace):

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
        self.api = None
        self.rbac = None

    def model(self, name, *args, **kwargs):
        prefixed_name = f"{self.name}_{name}"
        return super().model(prefixed_name, *args, **kwargs)

    def require_login(self, func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            api = self.api
            rbac = self.rbac
            user = rbac.get_current_user()
            if not rbac.is_authenticated(user):
                return api.handle_unauthenticated()
            return func(*args, **kwargs)

        return wrapper

    def accept_roles(self, *roles):
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                api = self.api
                rbac = self.rbac
                user = rbac.get_current_user()
                if not rbac.is_authenticated(user):
                    return api.handle_unauthenticated()
                if not rbac.has_roles(user, *roles):
                    return api.handle_access_denied()
                return func(*args, **kwargs)

            return wrapper

        return decorator


class UIBlueprint(Blueprint):

    def __init__(self, name, import_name):
        self.ui = None
        self.rbac = None
        template_folder = "./templates"
        url_prefix = "/" if name == "home" else f"/{name}"
        super().__init__(
            name, import_name, template_folder=template_folder, url_prefix=url_prefix
        )

    def require_login(self, func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            ui = self.ui
            rbac = self.rbac
            user = rbac.get_current_user()
            if not rbac.is_authenticated(user):
                return ui.handle_unauthenticated()
            return func(*args, **kwargs)

        return wrapper

    def accept_roles(self, *roles):
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                ui = self.ui
                rbac = self.rbac
                user = rbac.get_current_user()
                if not rbac.is_authenticated(user):
                    return ui.handle_unauthenticated()
                if not rbac.has_roles(user, *roles):
                    return ui.handle_access_denied()
                return func(*args, **kwargs)

            return wrapper

        return decorator


class ProjectLoaderMixin:

    _project_state_key = "pigal_flask.project"

    def load_project(self, app):
        default_state = {"checked": False, "registry": None}
        state = app.extensions.setdefault(self._project_state_key, default_state)
        self._check_project_structure(app, state)
        return self._create_project_registry(app, state)

    def _check_project_structure(self, app, state):
        if not state["checked"]:
            checker = ProjectChecker()
            checker.check_project(app)
            state["checked"] = True

    def _create_project_registry(self, app, state):
        if state["registry"] is None:
            registry = ProjectRegistry()
            registry.inspect_app(app)
            state["registry"] = registry
        return state["registry"]


class UINavigation(ProjectLoaderMixin):

    def __init__(self):
        super().__init__()
        self._entries = []
        self._menus = {}

    def add_menu(self, id, label=None, to=None):
        self._entries.append(dict(id=id, label=label, parent=to))

    def add_link(self, id, label=None, to=None, endpoint=None, url=None):
        link = dict(id=id, label=label, parent=to, endpoint=endpoint, url=url)
        self._entries.append(link)

    def init_app(self, app):
        self.load_project(app)
        self._build_navigation()
        self._build_menus()
        app.jinja_env.globals.update(menus=self._menus)

    def _build_navigation(self):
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

    def _build_menus(self):
        self.__create_all_menus()
        self.__build_menu_tree()

    def __create_all_menus(self):
        menus = self._menus
        for entry in self._entries:
            if "url" in entry or "endpoint" in entry:
                continue
            menus[entry["id"]] = {
                "id": entry["id"],
                "label": entry["label"],
                "children": [],
            }

    def __build_menu_tree(self):
        menus = self._menus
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


class DBAdmin(ProjectLoaderMixin, Admin):

    def init_app(self, app, *args, **kwargs):
        super().init_app(app, *args, **kwargs)
        project_name = app.config["PIGAL_PROJECT_NAME"]
        self.name = f"{project_name} Admin"
        self.load_project(app)


class ProjectRegistry:

    def __init__(self):
        super().__init__()
        self.project_dir = None
        self.rbac = None
        self.pages = {}
        self.models = {}
        self.resources = {}
        self.navigations = {}

    def inspect_app(self, app):
        app.logger.debug("looking for modules...")
        self._find_project_dir(app)
        self._find_project_rbac(app)
        self._find_project_modules()

    def _find_project_rbac(self, app):
        auth_dir = os.path.join(self.project_dir, "modules", "auth")
        rbac_clsname = app.config.get("PIGAL_RBAC_CLASS")
        if os.path.isdir(auth_dir) and rbac_clsname:
            module = importlib.import_module("modules.auth.services")
            rbac_cls = getattr(module, rbac_clsname)
            self.rbac = rbac_cls()

    def _find_project_dir(self, app):
        project_dir = os.path.dirname(app.instance_path)
        while "app" in project_dir:
            project_dir = os.path.dirname(project_dir)
        self.project_dir = project_dir

    def _find_project_modules(self):
        modules_dir = os.path.join(self.project_dir, "modules")
        if os.path.isdir(modules_dir):
            for module_name in os.listdir(modules_dir):
                if module_name.startswith("_"):
                    continue
                self.__import_navigation(modules_dir, module_name)
                self.__import_pages(modules_dir, module_name)
                self.__import_resources(modules_dir, module_name)
                self.__import_models(modules_dir, module_name)

    def __import_navigation(self, modules_dir, module_name):
        file_path = os.path.join(modules_dir, module_name, "navigation.py")
        if os.path.isfile(file_path):
            root = f"modules.{module_name}.navigation"
            module = importlib.import_module(root)
            self.navigations[module_name] = module

    def __import_pages(self, modules_dir, module_name):
        file_path = os.path.join(modules_dir, module_name, "pages.py")
        if os.path.isfile(file_path):
            root = f"modules.{module_name}.pages"
            module = importlib.import_module(root)
            self.pages[module_name] = module

    def __import_resources(self, modules_dir, module_name):
        file_path = os.path.join(modules_dir, module_name, "resources.py")
        if os.path.isfile(file_path):
            root = f"modules.{module_name}.resources"
            module = importlib.import_module(root)
            self.resources[module_name] = module

    def __import_models(self, modules_dir, module_name):
        module_dir = os.path.join(modules_dir, module_name)
        if os.path.isfile(os.path.join(module_dir, "models.py")):
            root = f"modules.{module_name}.models"
            module = importlib.import_module(root)
            self.models[module_name] = module
            if os.path.isfile(os.path.join(module_dir, "admin.py")):
                importlib.import_module(f"modules.{module_name}.admin")


class ProjectChecker:

    REQUIRED_DIRS = ("app", "modules")
    REQUIRED_CONFIG = (
        "PIGAL_PROJECT_NAME",
        "PIGAL_PROJECT_VERSION",
        "PIGAL_DB_URI_TEMPLATE",
        "PIGAL_RBAC_CLASS",
    )

    def check_project(self, app):
        app.logger.debug("checking project...")
        project_dir = self._find_project_dir(app)
        self._check_dir(project_dir)
        self._check_config(app.config)

    def _find_project_dir(self, app):
        project_dir = os.path.dirname(app.instance_path)
        while "app" in project_dir:
            project_dir = os.path.dirname(project_dir)
        return project_dir

    def _check_dir(self, project_dir):
        missing = []
        for name in self.REQUIRED_DIRS:
            required_dir = os.path.join(project_dir, name)
            if not os.path.isdir(required_dir):
                msg = f"'{name}' directory is required but not found"
                missing.append(msg)
        if len(missing) > 0:
            raise InvalidProjectStructure("\n".join(missing))

    def _check_config(self, config):
        missing = []
        for name in self.REQUIRED_CONFIG:
            if name not in config:
                missing.append(f"'{name}' is missing in app.config")
        if len(missing) > 0:
            raise InvalidProjectConfig("\n".join(missing))
