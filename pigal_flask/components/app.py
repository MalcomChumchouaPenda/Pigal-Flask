import os
import inspect
import importlib
from pathlib import Path
from ..exceptions import InvalidProjectStructure


class AppRegistry:

    REQUIRED_DIRS = (
        "app",
        "modules",
        "modules/auth",
        "modules/home",
    )

    def __init__(self, filename):
        super().__init__()
        self.project_dir = self._find_project_dir(filename)
        self._check_dir(self.project_dir)

    def _find_project_dir(self, filename):
        project_dir = os.path.dirname(filename)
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

    def load_modules(self, pattern):
        module_names = self._find_python_modules(pattern)
        for module_name in module_names:
            importlib.import_module(module_name)
        return module_names

    def find_instances(self, pattern, target_cls):
        module_names = self._find_python_modules(pattern)
        found_instances = []
        for module_name in module_names:
            module = importlib.import_module(module_name)
            for attr in vars(module).values():
                if isinstance(attr, target_cls):
                    found_instances.append(attr)
        return found_instances

    def find_subclasses(self, pattern, target_cls):
        module_names = self._find_python_modules(pattern)
        found_classes = []
        for module_name in module_names:
            module = importlib.import_module(module_name)
            for attr in vars(module).values():
                if inspect.isclass(attr) and issubclass(attr, target_cls):
                    if attr is target_cls:
                        continue
                    found_classes.append(attr)
        return found_classes

    def _find_python_modules(self, pattern):
        root = Path(self.project_dir)
        glob_pattern = pattern.replace(".", "/").replace("*", "**")
        paths = [
            *root.glob(f"{glob_pattern}.py"),
            *root.glob(f"{glob_pattern}/__init__.py"),
        ]
        filter_ = self._is_public_module
        converter = self._to_import_path
        return sorted(
            {
                converter(path, root)
                for path in paths
                if path.is_file() and filter_(path, root)
            }
        )

    @classmethod
    def _to_import_path(cls, path, root):
        path = Path(path)
        root = Path(root)
        relative = path.relative_to(root)
        if relative.name == "__init__.py":
            relative = relative.parent
        else:
            relative = relative.with_suffix("")
        return ".".join(relative.parts)

    @classmethod
    def _is_public_module(cls, path, root):
        relative = path.relative_to(root)
        parts = relative.parts
        return all(not part.startswith("_") for part in parts if part != "__init__.py")
