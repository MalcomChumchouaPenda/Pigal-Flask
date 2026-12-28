import os
import re
import inspect
import importlib
from pathlib import Path

from blinker import Namespace
from flask import Blueprint
from flask_restx import Api, Resource, fields
from flask_sqlalchemy import SQLAlchemy

from .exceptions import InvalidProjectStructure
from .components.ui import UINavigation, UIBlueprint
from .components.api import APINamespace, APIService
from .components.db import DBAdmin, DBModel, DBModelView, DBSecurityView, DBSecurity
from .mixins import RBACErrorHandlerMixin, RBACServiceMixin, ConfigCheckerMixin


class ProjectRegistry:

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


class ProjectAPI(RBACErrorHandlerMixin):

    def __init__(self, registry=None, app=None, **kwargs):
        super().__init__()
        self.registry = registry
        self.init_error_handlers()
        self.Service = APIService
        self.Namespace = APINamespace
        self.Resource = Resource
        self.fields = fields
        self.blueprint = Blueprint("api", __name__, url_prefix="/api")
        self._rest_api = Api(self.blueprint, **kwargs)
        self._event_bus = Namespace()
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        if self.registry:
            self.load_project(app, self.registry)
        rest_api = self._rest_api
        rest_api.title = app.config["PIGAL_PROJECT_NAME"] + " API"
        rest_api.version = app.config["PIGAL_PROJECT_VERSION"]
        app.register_blueprint(self.blueprint)
        app.jinja_env.globals.update(api=self)
        app.extensions["api"] = self

    def load_project(self, app, registry):
        for ns in registry.find_instances("modules.*/resources", APINamespace):
            self.add_namespace(ns)
            app.logger.info(f"Register api namespace: {ns.name}")

    def add_namespace(self, ns):
        self._rest_api.add_namespace(ns, path=ns.path)

    def signal(self, name):
        return self._event_bus.signal(name)


class ProjectUI(RBACErrorHandlerMixin, ConfigCheckerMixin):

    required_config = (
        "PIGAL_PROJECT_NAME",
        "PIGAL_PROJECT_VERSION",
    )

    def __init__(self, registry=None, app=None):
        super().__init__()
        self.registry = registry
        self.init_error_handlers()
        self.Blueprint = UIBlueprint
        self.navigation = UINavigation()
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        app.extensions["ui"] = self
        self.check_config(app.config)
        if self.registry:
            self.load_project(app, self.registry)
        self._prepare_navigation(app)

    def _prepare_navigation(self, app):
        nav = self.navigation
        nav.build_navigation()
        nav.build_menus()
        app.jinja_env.globals.update(ui=self)

    def load_project(self, app, registry):
        registry.load_modules("modules.*/navigation")
        for bp in registry.find_instances("modules.*/pages", UIBlueprint):
            app.register_blueprint(bp)
            app.logger.info(f"Register ui pages: {bp.name}")

    def visible_menu(self, root):
        return self.navigation.visible_menu(root)

    def add_menu(self, id, label=None, to=None):
        self.navigation.add_menu(id, label=label, to=to)

    def add_link(self, id, label=None, to=None, endpoint=None, url=None):
        self.navigation.add_link(id, label=label, to=to, endpoint=endpoint, url=url)


class ProjectDB(ConfigCheckerMixin, SQLAlchemy):

    ModelView = DBModelView
    required_config = (
        "PIGAL_PROJECT_NAME",
        "PIGAL_DB_URI_TEMPLATE",
        "PIGAL_DB_SECURITY_PATH",
        "PIGAL_DB_SECURITY_KEY",
        "PIGAL_DB_ROOT_PASSWORD",
    )

    def __init__(self, registry, *args, **kwargs):
        kwargs.setdefault("model_class", DBModel)
        super().__init__(*args, **kwargs)
        self.registry = registry
        self.admin = DBAdmin()
        self.security = DBSecurity()
        self.login_view = DBSecurityView()

    def init_app(self, app):
        app.logger.debug("looking for databases...")
        app.extensions["db"] = self
        app.jinja_env.globals.update(db=self)
        self.check_config(app.config)
        self._prepare_default_db(app)
        self._prepare_modules_db(app)
        self._configure_db_security(app.config)
        self._configure_db_admin()
        self.admin.init_app(app)
        super().init_app(app)

    def _configure_db_security(self, config):
        kwargs = dict(project_dir=self.registry.project_dir)
        path = config["PIGAL_DB_SECURITY_PATH"]
        key = config["PIGAL_DB_SECURITY_KEY"]
        pwd = config["PIGAL_DB_ROOT_PASSWORD"]
        security = self.security
        security.init_store(path.format_map(kwargs), key)
        security.create_user("root", pwd)
        self.admin.add_view(self.login_view)

    def _prepare_default_db(self, app):
        registry = self.registry
        uri = self._prepare_uri(app, registry, "default")
        app.config["SQLALCHEMY_DATABASE_URI"] = uri
        app.logger.debug(f"Prepare database: default => {uri}")

    def _prepare_modules_db(self, app):
        bind_keys = {}
        registry = self.registry
        for module_name in registry.load_modules("modules.*/models"):
            module_id = re.search(r"^modules\.(.+)\.models$", module_name).group(1)
            uri = self._prepare_uri(app, registry, module_id)
            bind_keys[module_id] = uri
            app.logger.debug(f"Prepare database: {module_id} => {uri}")
        app.config["SQLALCHEMY_BINDS"] = bind_keys

    def _configure_db_admin(self):
        registry = self.registry
        for view_cls in registry.find_subclasses("modules.*/admin", self.ModelView):
            view = view_cls(view_cls.model, self.session)
            self.admin.add_view(view)

    @classmethod
    def _prepare_uri(cls, app, registry, module_id):
        project_dir = registry.project_dir
        uri_template = app.config["PIGAL_DB_URI_TEMPLATE"]
        uri_args = {"project_dir": project_dir, "module_id": module_id}
        return uri_template.format_map(uri_args)

    def add_view(self, view):
        self.admin.add_view(view)


class ProjectRBAC:

    def __init__(self, registry, app=None):
        super().__init__()
        self.registry = registry
        self.service = None
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        app.extensions["rbac"] = self
        app.jinja_env.globals.update(rbac=self)
        service_path = "modules/auth/services"
        service_classes = self.registry.find_subclasses(service_path, RBACServiceMixin)
        if len(service_classes) > 0:
            service_cls = service_classes[0]
            self.service = service_cls()

    def get_current_user(self):
        return self.service.get_current_user()

    def is_authenticated(self, user):
        return self.service.is_authenticated(user)

    def has_roles(self, user, *roles):
        return self.service.has_roles(user, *roles)

    def has_permissions(self, user, *permissions):
        return self.service.has_permissions(user, *permissions)
