import os
import importlib
from sqlalchemy.orm import declared_attr


def __find_key(cls):
    name_parts = cls.__module__.split(".")
    i = name_parts.index("models")
    return name_parts[i - 1]


@declared_attr
def bind_key(cls):
    return __find_key(cls)


@declared_attr
def tablename(cls):
    key = __find_key(cls)
    name = cls.__name__.lower()
    return f"{key}_{name}"


class ModuleRegistry:

    def __init__(self):
        super().__init__()
        self.project_dir = None
        self.navigations = {}
        self.pages = {}
        self.resources = {}

    def inspect_app(self, app):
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
