import os
import warnings
import importlib
from functools import wraps

from flask import Blueprint
from flask_restx import Api, Resource, fields
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import SAWarning

from .utils import tablename, bind_key
from .internals import UINavigation, UIBlueprint, DBAdmin, APINamespace, ProjectLoaderMixin


class ProjectAPI(ProjectLoaderMixin):


    def __init__(self, app=None, **kwargs):
        super().__init__()
        # private configuration
        self.blueprint = Blueprint("api", __name__, url_prefix="/api")
        self._rest_api = Api(self.blueprint, **kwargs)
        self._unauthenticated_handler = None
        self._access_denied_handler = None

        # public tools
        self.Namespace = APINamespace
        self.Resource = Resource
        self.fields = fields
        self.rbac = None

        # final configuration
        if app is not None:
            self.init_app(app)


    def init_app(self, app):
        registry = self.load_project(app)
        rest_api = self._rest_api
        rest_api.title = app.config["PIGAL_PROJECT_NAME"] + " API"
        rest_api.version = app.config["PIGAL_PROJECT_VERSION"]
        app.register_blueprint(self.blueprint)
        for name, module in registry.resources.items():
            for attr in vars(module).values():
                if isinstance(attr, APINamespace):
                    self.add_namespace(attr)
                    app.logger.info(f"Register api namespace: {name}")

    
    def add_namespace(self, ns):
        ns.api = self
        ns.rbac = self.rbac
        self._rest_api.add_namespace(ns, path=f"/{ns.name}")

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





class ProjectUI(ProjectLoaderMixin):


    def __init__(self, app=None):
        super().__init__()
        self._unauthenticated_handler = None
        self._access_denied_handler = None
        self.rbac = None
        
        self.Blueprint = UIBlueprint
        self.navigation = UINavigation()
        self.admin = DBAdmin()
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        self.navigation.init_app(app)
        self.admin.init_app(app)
        registry = self.load_project(app)
        for name, module in registry.pages.items():
            for attr in vars(module).values():
                if isinstance(attr, UIBlueprint):
                    attr.ui = self
                    attr.rbac = self.rbac
                    app.register_blueprint(attr)
                    app.logger.info(f"Register ui pages: {name}")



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
        self._prepare_default_db_config(app, registry)
        self._prepare_modules_db_config(app, registry)
        super().init_app(app)


    def _prepare_default_db_config(self, app, registry):
        uri_template = app.config["PIGAL_DB_URI_TEMPLATE"]
        uri_args = {"project_dir": registry.project_dir, "module_id":"default"}
        uri = uri_template.format_map(uri_args)
        min_uri = self.__minify_uri(uri)
        app.config["SQLALCHEMY_DATABASE_URI"] = uri
        app.logger.debug(f"Prepare database: default => {min_uri}")

    def _prepare_modules_db_config(self, app, registry):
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



