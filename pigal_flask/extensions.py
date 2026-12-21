import os
import warnings
import importlib
from functools import wraps

from flask import Blueprint
from flask_admin import Admin
from flask_restx import Api, Namespace
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import SAWarning

from .components import UINavigation, DBAdmin
from .utils import ProjectLoaderMixin, tablename, bind_key


class ProjectAPI(ProjectLoaderMixin):

    def __init__(self, app=None):
        super().__init__()
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        registry = self.load_project(app)
        self._prepare_rest_api(app)
        self._register_resources(app, registry)

    def _prepare_rest_api(self, app):
        config = app.config
        title = config["PIGAL_PROJECT_NAME"] + " API"
        version = config["PIGAL_PROJECT_VERSION"]
        api_bp = Blueprint("api", __name__, url_prefix="/api")
        rest_api = Api(api_bp, title=title, version=version)
        app.register_blueprint(api_bp)
        self._rest_api = rest_api
        self._api_bp = api_bp

    def _register_resources(self, app, registry):
        rest_api = self._rest_api
        for name, module in registry.resources.items():
            for attr in vars(module).values():
                if isinstance(attr, Namespace):
                    ns = self.__prefix_api_model(attr)
                    rest_api.add_namespace(ns, path=f"/{name}")
                    app.logger.info(f"Register api namespace: {name} => /{name}")

    def __prefix_api_model(self, namespace):
        original = namespace.model

        def model(name, *args, **kwargs):
            name = f"{namespace.name}_{name}"
            return original(name, *args, **kwargs)

        namespace.model = model
        return namespace


class ProjectUI(ProjectLoaderMixin):

    def __init__(self, app=None):
        super().__init__()
        self.navigation = UINavigation()
        self.admin = DBAdmin()
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        registry = self.load_project(app)
        self._register_pages(app, registry)
        self.navigation.init_app(app)
        self.admin.init_app(app)

    def _register_pages(self, app, registry):
        for name, module in registry.pages.items():
            for attr in vars(module).values():
                if isinstance(attr, Blueprint):
                    attr.template_folder = "./templates"
                    url_prefix = "/" if name == "home" else f"/{name}"
                    app.register_blueprint(attr, url_prefix=url_prefix)
                    app.logger.info(f"Register ui pages: {name} => {url_prefix}")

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


class ProjectDB(ProjectLoaderMixin, SQLAlchemy):

    def __init__(self, *args, **kwargs):
        kwargs["disable_autonaming"] = True
        super().__init__(*args, **kwargs)
        setattr(self.Model, "__tablename__", tablename)
        setattr(self.Model, "__bind_key__", bind_key)


    def init_app(self, app):
        app.logger.debug("looking for databases...")
        registry = self.load_project(app)
        self.__prepare_default_db_config(app, registry)
        self.__prepare_modules_db_config(app, registry)
        super().init_app(app)


    def __prepare_default_db_config(self, app, registry):
        uri_template = app.config["PIGAL_DB_URI_TEMPLATE"]
        uri_args = {"project_dir": registry.project_dir, "module_id":"default"}
        uri = uri_template.format_map(uri_args)
        min_uri = self.__minify_uri(uri)
        app.config["SQLALCHEMY_DATABASE_URI"] = uri
        app.logger.debug(f"Prepare database: default => {min_uri}")

    def __prepare_modules_db_config(self, app, registry):
        uri_template = app.config["PIGAL_DB_URI_TEMPLATE"]
        uri_args = {"project_dir": registry.project_dir}
        bind_keys = {}
        for name in registry.models.keys():
            uri_args["module_id"] = name
            uri = uri_template.format_map(uri_args)
            min_uri = self.__minify_uri(uri)
            bind_keys[name] = uri
            app.logger.debug(f"Prepare database: {name} => {min_uri}")
        app.config["SQLALCHEMY_BINDS"] = bind_keys


    @classmethod
    def __minify_uri(cls, uri):
        if len(uri) > 50:
            return uri[:20] + "..." + uri[-20:]
        return uri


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


