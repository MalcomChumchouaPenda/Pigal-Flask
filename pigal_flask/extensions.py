import os
import re
import inspect
import importlib
from pathlib import Path
import warnings

from flask import Blueprint
from flask_restx import Api, Resource, fields
from flask_sqlalchemy import SQLAlchemy
from flask_sqlalchemy.model import Model
from flask_sqlalchemy.query import Query
from sqlalchemy.exc import SAWarning

from .interfaces import RBACErrorHandlerMixin, RBACMixin
from .utils import tablename, bind_key, check_config, to_import_path
from .exceptions import InvalidAppConfig, InvalidProjectStructure
from .components import UINavigation, UIBlueprint, DBAdmin, APINamespace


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
        return sorted(
            {
                to_import_path(path, root)
                for path in paths
                if path.is_file() and self._is_public_module(path, root)
            }
        )

    @classmethod
    def _is_public_module(cls, path, root):
        relative = path.relative_to(root)
        parts = relative.parts
        return all(not part.startswith("_") for part in parts if part != "__init__.py")


class ProjectAPI(RBACErrorHandlerMixin):

    def __init__(self, registry=None, app=None, **kwargs):
        super().__init__()
        self.registry = registry
        self.init_rbac_error_handlers()
        self.blueprint = Blueprint("api", __name__, url_prefix="/api")
        self._rest_api = Api(self.blueprint, **kwargs)
        self.Namespace = APINamespace
        self.Resource = Resource
        self.fields = fields
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        if self.registry:
            self.load_project(app, self.registry)
        rest_api = self._rest_api
        rest_api.title = app.config["PIGAL_PROJECT_NAME"] + " API"
        rest_api.version = app.config["PIGAL_PROJECT_VERSION"]
        app.register_blueprint(self.blueprint)

    def load_project(self, app, registry):
        rbac_classes = registry.find_subclasses("modules/auth/services", RBACMixin)
        if len(rbac_classes) > 0:
            rbac_cls = rbac_classes[0]
            self.rbac = rbac_cls()
        for ns in registry.find_instances("modules.*/resources", APINamespace):
            self.add_namespace(ns)
            app.logger.info(f"Register api namespace: {ns.name}")

    def add_namespace(self, ns):
        ns.rbac = self.rbac
        ns.rbac_error_handler = self
        self._rest_api.add_namespace(ns, path=f"/{ns.name}")


class ProjectUI(RBACErrorHandlerMixin):

    REQUIRED_CONFIG = (
        "PIGAL_PROJECT_NAME",
        "PIGAL_PROJECT_VERSION",
    )

    def __init__(self, registry=None, app=None):
        super().__init__()
        self.registry = registry
        self.init_rbac_error_handlers()
        self.Blueprint = UIBlueprint
        self.navigation = UINavigation()
        self.admin = DBAdmin()
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        check_config(self.REQUIRED_CONFIG, app.config, InvalidAppConfig)
        self.admin.init_app(app)
        if self.registry:
            self.load_project(app, self.registry)
        self._prepare_navigation(app)

    def _prepare_navigation(self, app):
        nav = self.navigation
        nav.build_navigation()
        nav.build_menus()
        app.jinja_env.globals.update(menus=nav.menus)

    def load_project(self, app, registry):
        registry.load_modules("modules.*/navigation")
        rbac_classes = registry.find_subclasses("modules/auth/services", RBACMixin)
        if len(rbac_classes) > 0:
            rbac_cls = rbac_classes[0]
            self.rbac = rbac_cls()
        for bp in registry.find_instances("modules.*/pages", UIBlueprint):
            bp.rbac_error_handler = self
            bp.rbac = self.rbac
            app.register_blueprint(bp)
            app.logger.info(f"Register ui pages: {bp.name}")

    def add_menu(self, id, label=None, to=None):
        self.navigation.add_menu(id, label=label, to=to)

    def add_link(self, id, label=None, to=None, endpoint=None, url=None):
        self.navigation.add_link(id, label=label, to=to, endpoint=endpoint, url=url)

    def add_admin_view(self, view):
        self.admin.add_view(view)


warnings.filterwarnings(
    "ignore",  # Action: Ignore the warning
    category=SAWarning,  # Category of the warning
    message=".*bind_key.*",  # Message pattern to match
    module="flask_sqlalchemy",  # Only suppress from this specific module
)


class ProjectDB(SQLAlchemy):

    REQUIRED_CONFIG = ("PIGAL_DB_URI_TEMPLATE",)

    def __init__(
        self,
        registry,
        app=None,
        *,
        metadata=None,
        session_options=None,
        query_class=Query,
        model_class=Model,
        engine_options=None,
        add_models_to_shell=True,
        disable_autonaming=True,
    ):
        super().__init__(
            app,
            metadata=metadata,
            session_options=session_options,
            query_class=query_class,
            model_class=model_class,
            engine_options=engine_options,
            add_models_to_shell=add_models_to_shell,
            disable_autonaming=disable_autonaming,
        )
        self.registry = registry
        setattr(self.Model, "__tablename__", tablename)
        setattr(self.Model, "__bind_key__", bind_key)

    def init_app(self, app):
        app.logger.debug("looking for databases...")
        check_config(self.REQUIRED_CONFIG, app.config, InvalidAppConfig)
        self._prepare_default_db(app)
        self._prepare_modules_db(app)
        super().init_app(app)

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
        registry.load_modules("modules.*/admin")

    @classmethod
    def _prepare_uri(cls, app, registry, module_id):
        project_dir = registry.project_dir
        uri_template = app.config["PIGAL_DB_URI_TEMPLATE"]
        uri_args = {"project_dir": project_dir, "module_id": module_id}
        return uri_template.format_map(uri_args)
