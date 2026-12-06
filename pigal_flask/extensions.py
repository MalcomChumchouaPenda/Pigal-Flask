import os
import warnings
import importlib
from functools import wraps

from flask import Blueprint
from flask_restx import Api, Namespace
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import SAWarning

from . import exceptions as exc
from . import utils
from .utils import ModuleRegistry


class ProjectManager:

    def __init__(self, app=None):
        super().__init__()
        self._project_dir = None
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        """Initializes the Flask app"""
        self._find_project_dir(app)
        self._check_project_structure()
        self._check_project_config(app)
        self._setup_rest_api(app)
        self._register_modules(app)

    def _find_project_dir(self, app):
        project_dir = os.path.dirname(app.instance_path)
        while "app" in project_dir:
            project_dir = os.path.dirname(project_dir)
        self._project_dir = project_dir

    def _check_project_structure(self):
        project_dir = self._project_dir
        for required_name in ("app", "modules"):
            required_dir = os.path.join(project_dir, required_name)
            if not os.path.isdir(required_dir):
                msg = f"'{required_name}' directory is required but not found"
                raise exc.InvalidProjectStructure(msg)

    def _check_project_config(self, app):
        for name in ("PIGAL_PROJECT_NAME", "PIGAL_PROJECT_VERSION"):
            if name not in app.config:
                msg = f"Configuration parameter '{name}' is missing"
                raise exc.InvalidProjectConfig(msg)

    def _setup_rest_api(self, app):
        config = app.config
        title = config["PIGAL_PROJECT_NAME"] + " API"
        version = config["PIGAL_PROJECT_VERSION"]
        api_bp = Blueprint("api", __name__, url_prefix="/api")
        api = Api(api_bp, title=title, version=version)
        app.register_blueprint(api_bp)
        self.api_bp = api_bp
        self.api = api

    def _register_modules(self, app):
        app.logger.debug("looking for modules...")
        modules_dir = os.path.join(self._project_dir, "modules")
        if os.path.isdir(modules_dir):
            for name in os.listdir(modules_dir):
                if name.startswith("_"):
                    continue
                # module_dir = os.path.join(modules_dir, name)
                self._register_api(app, name)
                self._register_ui(app, name)

    def _register_ui(self, app, name):
        try:
            root = f"modules.{name}.pages"
            module = importlib.import_module(root)
        except (ModuleNotFoundError, AttributeError) as e:
            app.logger.warning(e)
            return

        for attr in vars(module).values():
            if isinstance(attr, Blueprint):
                attr.template_folder = "./templates"
                url_prefix = "/" if name == "home" else f"/{name}"
                app.register_blueprint(attr, url_prefix=url_prefix)
                app.logger.info(f"Register ui: {root} => {url_prefix}")
                return True

    def _register_api(self, app, name):
        try:
            root = f"modules.{name}.resources"
            module = importlib.import_module(root)
        except (ModuleNotFoundError, AttributeError) as e:
            app.logger.warning(e)
            return False

        for attr in vars(module).values():
            if isinstance(attr, Namespace):
                ns = self._prefix_api_model(attr)
                self.api.add_namespace(ns, path=f"/{name}")
                app.logger.info(f"Register api: {root} => /{name}")
                return True

    def _prefix_api_model(self, namespace):
        original = namespace.model

        def model(name, *args, **kwargs):
            name = f"{namespace.name}_{name}"
            return original(name, *args, **kwargs)

        namespace.model = model
        return namespace


warnings.filterwarnings(
    "ignore",  # Action: Ignore the warning
    category=SAWarning,  # Category of the warning
    message=".*bind_key.*",  # Message pattern to match
    module="flask_sqlalchemy",  # Only suppress from this specific module
)


class ProjectDB(SQLAlchemy):

    def __init__(self, *args, **kwargs):
        kwargs["disable_autonaming"] = True
        super().__init__(*args, **kwargs)
        setattr(self.Model, "__tablename__", utils.tablename)
        setattr(self.Model, "__bind_key__", utils.bind_key)

    def init_app(self, app):
        self._check_db_config(app)
        self._prepare_db(app)
        super().init_app(app)

    def _check_db_config(self, app):
        for name in ("PIGAL_DB_URI_TEMPLATE",):
            if name not in app.config:
                msg = f"Configuration parameter '{name}' is missing"
                raise exc.InvalidProjectConfig(msg)

    @classmethod
    def _minify_uri(cls, uri):
        if len(uri) > 50:
            return uri[:20] + "..." + uri[-20:]
        return uri

    def _prepare_db(self, app):
        app.logger.debug("looking for databases...")
        project_dir = os.path.dirname(app.instance_path)
        uri_template = app.config["PIGAL_DB_URI_TEMPLATE"]
        uri_args = {"project_dir": project_dir}

        # by default
        uri_args["backend_id"] = "default"
        uri = uri_template.format_map(uri_args)
        min_uri = self._minify_uri(uri)
        app.config["SQLALCHEMY_DATABASE_URI"] = uri
        app.logger.debug(f"Prepare database: default => {min_uri}")

        # by backends
        backends_dir = os.path.join(project_dir, "backends")
        bind_keys = {}
        if os.path.isdir(backends_dir):
            for name in os.listdir(backends_dir):
                if name.startswith("_"):
                    continue
                modelspath = os.path.join(backends_dir, name, "models.py")
                if not os.path.isfile(modelspath):
                    continue
                _ = importlib.import_module(f"backends.{name}.models")

                # create binds for sqlalchemy
                uri_args["backend_id"] = name
                uri = uri_template.format_map(uri_args)
                min_uri = self._minify_uri(uri)
                bind_keys[name] = uri
                app.logger.debug(f"Prepare database: {name} => {min_uri}")

        # store models binds
        app.config["SQLALCHEMY_BINDS"] = bind_keys


class ProjectRBAC:

    def __init__(self, app=None):
        super().__init__()
        self._is_authenticated = None
        self._has_roles = None
        self._on_unauthenticated = None
        self._on_unauthorized = None
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        _ = importlib.import_module(f"modules.auth.services")

    def identity_checker(self, method):
        self._is_authenticated = method
        return method

    def role_checker(self, method):
        self._has_roles = method
        return method

    def unauthenticated_handler(self, method):
        self._on_unauthenticated = method
        return method

    def unauthorized_handler(self, method):
        self._on_unauthorized = method
        return method

    def login_required(self, func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not self._is_authenticated():
                return self._on_unauthenticated()
            return func(*args, **kwargs)

        return wrapper

    def roles_accepted(self, *roles):
        def decorator(func):
            @wraps(func)
            def wrapper(*args, **kwargs):
                if not self._is_authenticated():
                    return self._on_unauthenticated()
                if not self._has_roles(*roles):
                    return self._on_unauthorized()
                return func(*args, **kwargs)

            return wrapper

        return decorator


class ProjectNavigation:

    def __init__(self):
        super().__init__()
        self._entries = []
        self._menus = {}
        self._registry = None

    def add_menu(self, id, label=None, to=None):
        self._entries.append(dict(id=id, label=label, parent=to))

    def add_link(self, id, label=None, to=None, endpoint=None, url=None):
        self._entries.append(
            dict(id=id, label=label, parent=to, endpoint=endpoint, url=url)
        )

    def init_app(self, app):
        self._inspect_project(app)
        self._build_navigation()
        self._build_menus()
        app.jinja_env.globals.update(menus=self._menus)

    def _inspect_project(self, app):
        self._registry = ModuleRegistry()
        self._registry.inspect_app(app)

    def _build_navigation(self):
        self.add_menu('public_primary_nav')
        self.add_menu('public_secondary_nav')
        self.add_menu('public_utility_nav')
        self.add_menu('public_account_nav')
        self.add_menu('public_legal_nav')
        self.add_menu('public_social_nav')
        self.add_menu('auth_primary_nav')
        self.add_menu('auth_utility_nav')
        self.add_menu('dashboard_primary_nav')
        self.add_menu('dashboard_secondary_nav')
        self.add_menu('dashboard_utility_nav')
        self.add_menu('dashboard_account_nav')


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
