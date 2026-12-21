import os
import importlib
from sqlalchemy.orm import declared_attr
from .exceptions import InvalidProjectConfig, InvalidProjectStructure


def find_key(import_name, near):
    name_parts = import_name.split(".")
    i = name_parts.index(near)
    return name_parts[i - 1]


@declared_attr
def bind_key(cls):
    return find_key(cls.__module__, "models")


@declared_attr
def tablename(cls):
    key = find_key(cls.__module__, "models")
    name = cls.__name__.lower()
    return f"{key}_{name}"


class ModuleRegistry:

    def __init__(self):
        super().__init__()
        self.project_dir = None
        self.navigations = {}
        self.pages = {}
        self.resources = {}
        self.models = {}

    def inspect_app(self, app):
        app.logger.debug("looking for modules...")
        self._find_project_dir(app)
        self._find_project_modules()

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

    REQUIRED_DIRS = ('app', 'modules')
    REQUIRED_CONFIG = (
        "PIGAL_PROJECT_NAME", 
        "PIGAL_PROJECT_VERSION", 
        "PIGAL_DB_URI_TEMPLATE",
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


class ProjectLoaderMixin:

    _project_state_key = "pigal_flask.project"

    def load_project(self, app):
        default_state = {"checked": False, "registry": None}
        state = app.extensions.setdefault(self._project_state_key, default_state)
        self.__check_project_structure(app, state)
        return self.__create_module_registry(app, state)

    def __check_project_structure(self, app, state):
        if not state["checked"]:
            checker = ProjectChecker()
            checker.check_project(app)
            state["checked"] = True

    def __create_module_registry(self, app, state):
        if state["registry"] is None:
            registry = ModuleRegistry()
            registry.inspect_app(app)
            state["registry"] = registry
        return state["registry"]
