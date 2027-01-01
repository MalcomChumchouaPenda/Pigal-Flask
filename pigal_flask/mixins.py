import os
import re
import inspect
import importlib
from pathlib import Path
from functools import wraps
from abc import ABC, abstractmethod
from werkzeug.exceptions import HTTPException
from flask import current_app
from cookiecutter.main import cookiecutter
from .exceptions import InvalidAppConfig, InvalidProjectStructure


class HTTPErrorHandlerMixin:

    def init_http_error_handlers(self):
        self._http_exception_handler = None
        self._exception_handler = None

    def http_exception_handler(self, func):
        self._http_exception_handler = func
        return func

    def exception_handler(self, func):
        self._exception_handler = func
        return func

    def register_http_error_handlers(self, app):
        app.register_error_handler(HTTPException, self._http_exception_handler)
        app.register_error_handler(Exception, self._exception_handler)


class RBACErrorHandlerMixin:

    def init_rbac_error_handlers(self):
        self._unauthenticated_handler = None
        self._access_denied_handler = None

    def unauthenticated_handler(self, func):
        self._unauthenticated_handler = func
        return func

    def access_denied_handler(self, func):
        self._access_denied_handler = func
        return func

    def handle_unauthenticated(self):
        return self._unauthenticated_handler()

    def handle_access_denied(self):
        return self._access_denied_handler()


class RBACAccessControllerMixin:

    def init_protection(self, error_handler_id):
        self.rbac_error_handler_id = error_handler_id

    def require_login(self, func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            extensions = current_app.extensions
            authentication = extensions["api"].authentication
            user = authentication.get_current_user()
            if not authentication.is_authenticated(user):
                error_handler = extensions[self.rbac_error_handler_id]
                return error_handler.handle_unauthenticated()
            return func(*args, **kwargs)

        wrapper._login_required = True
        return wrapper

    def accept_roles(self, *roles):
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                extensions = current_app.extensions
                authentication = extensions["api"].authentication
                user = authentication.get_current_user()
                if not authentication.is_authenticated(user):
                    error_handler = extensions[self.rbac_error_handler_id]
                    return error_handler.handle_unauthenticated()
                authorization = extensions["api"].authorization
                if not authorization.has_roles(user, *roles):
                    error_handler = extensions[self.rbac_error_handler_id]
                    return error_handler.handle_access_denied()
                return func(*args, **kwargs)

            wrapper._accepted_roles = list(roles)
            return wrapper

        return decorator

    def accept_permissions(self, *permissions):
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                extensions = current_app.extensions
                authentication = extensions["api"].authentication
                user = authentication.get_current_user()
                if not authentication.is_authenticated(user):
                    error_handler = extensions[self.rbac_error_handler_id]
                    return error_handler.handle_unauthenticated()
                authorization = extensions["api"].authorization
                if not authorization.has_permissions(user, *permissions):
                    error_handler = extensions[self.rbac_error_handler_id]
                    return error_handler.handle_access_denied()
                return func(*args, **kwargs)

            wrapper._accepted_permissions = list(permissions)
            return wrapper

        return decorator


class ProjectCheckerMixin:

    REQUIRED_PROJECT_FILES = ()
    REQUIRED_PROJECT_DIRS = (
        "app",
        "domains/auth",
        "domains/home",
        "themes",
    )

    def assert_config_exists(self, app, required):
        missing = []
        config = app.config
        for name in required:
            if name not in config:
                missing.append(f"'{name}' is missing")
        if len(missing) > 0:
            msg = f"Within app.config:\n"
            msg += "\n\t".join(missing)
            raise InvalidAppConfig(msg)

    def assert_directory_exists(self, root_dir, required):
        missing = []
        for name in required:
            dir_path = os.path.join(root_dir, name)
            if not os.path.isdir(dir_path):
                missing.append((f"'{name}' is missing"))
        if len(missing) > 0:
            msg = f"Within {root_dir}:\n"
            msg += "\n\t".join(missing)
            raise InvalidProjectStructure(msg)

    def assert_file_exists(self, root_dir, required):
        missing = []
        for name in required:
            file_path = os.path.join(root_dir, name)
            if not os.path.isfile(file_path):
                missing.append((f"'{name}' is missing"))
        if len(missing) > 0:
            msg = f"Within {root_dir}:\n"
            msg += "\n\t".join(missing)
            raise InvalidProjectStructure(msg)

    def check_project_dir(self, root_dir):
        for name in self.REQUIRED_PROJECT_DIRS:
            dir_path = os.path.join(root_dir, name)
            if not os.path.isdir(dir_path):
                return False
        for name in self.REQUIRED_PROJECT_FILES:
            file_path = os.path.join(root_dir, name)
            if not os.path.isfile(file_path):
                return False
        return True


class NameProviderMixin:

    @staticmethod
    def to_camel_case(name):
        words = re.split(r"[-_\s]+", name)
        return "".join(word.capitalize() for word in words if word)

    @staticmethod
    def to_kebab_case(name):
        name = re.sub(r"([a-z0-9])([A-Z])", r"\1-\2", name)
        return re.sub(r"[-_\s]+", "-", name).lower()

    @staticmethod
    def to_snake_case(name):
        name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
        name = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
        return name.lower()


class AuthenticationServiceMixin(ABC):

    #
    # Default users
    #
    @abstractmethod
    def create_default_user(self, user_id, password, **kwargs):
        pass

    #
    # Authentication methods
    #
    @abstractmethod
    def login(self, credentials):
        pass

    @abstractmethod
    def logout(self):
        pass

    @abstractmethod
    def get_current_user(self):
        pass

    @abstractmethod
    def is_authenticated(self, user_id):
        pass

    def has_authenticated_user(self):
        user = self.get_current_user()
        return self.is_authenticated(user)


class AuthorizationServiceMixin(ABC):

    #
    # Default roles/permissions
    #

    @abstractmethod
    def create_default_role(self, role_id, **kwargs):
        pass

    @abstractmethod
    def create_default_permission(self, permission_id, **kwargs):
        pass

    @abstractmethod
    def assign_default_role(self, user, role):
        pass

    @abstractmethod
    def assign_default_permission(self, user, permission):
        pass

    #
    # Authorization methods
    #

    @abstractmethod
    def has_role(self, user, role_id):
        pass

    @abstractmethod
    def has_permission(self, user, permission):
        pass

    def has_roles(self, user, *role_ids):
        method = self.has_role
        for role_id in role_ids:
            if method(user, role_id):
                return True
        return False

    def has_permissions(self, user, *permissions):
        method = self.has_permission
        for permission in permissions:
            if method(user, permission):
                return True
        return False


class ProjectLoaderMixin:

    REQUIRED_DIRS = (
        "app",
        "domains",
        "domains/auth",
        "domains/home",
    )

    def init_project_dir(self, app):
        self.project_dir = self._find_project_dir(app.root_path)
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

    def find_domain_names(self):
        domains_dir = os.path.join(self.project_dir, "domains")
        return [name for name in os.listdir(domains_dir) if not name.startswith("_")]

    def load_domain_modules(self, pattern):
        module_names = self._find_python_domains(pattern)
        for module_name in module_names:
            importlib.import_module(module_name)
        return module_names

    def find_instances(self, pattern, target_cls):
        module_names = self._find_python_domains(pattern)
        found_instances = []
        for module_name in module_names:
            module = importlib.import_module(module_name)
            for attr in vars(module).values():
                if isinstance(attr, target_cls):
                    found_instances.append(attr)
        return found_instances

    def find_subclasses(self, pattern, target_cls):
        module_names = self._find_python_domains(pattern)
        found_classes = []
        for module_name in module_names:
            module = importlib.import_module(module_name)
            for attr in vars(module).values():
                if inspect.isclass(attr) and issubclass(attr, target_cls):
                    if attr is target_cls:
                        continue
                    found_classes.append(attr)
        return found_classes

    def _find_python_domains(self, pattern):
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


class ProjectBuilderMixin:

    templates_dir = os.path.dirname(__file__)
    templates_dir = os.path.join(templates_dir, "cookiecutters")

    def makedir(self, root_dir, template_name, extra_context, replace=False):
        template_path = os.path.join(self.templates_dir, template_name)
        cookiecutter(
            template_path,
            no_input=True,
            output_dir=root_dir,
            extra_context=extra_context,
            overwrite_if_exists=replace,
            skip_if_file_exists=not replace,
        )
