import re
from blinker import Namespace
from flask import Blueprint
from flask_restx import Api, Resource, fields
from flask_sqlalchemy import SQLAlchemy
from .components.ui import UINavigation, UIBlueprint
from .components.api import APINamespace, APIService
from .components.db import DBAdmin, DBModel, DBModelView, DBSecurityView, DBSecurity
from .mixins import (
    RBACErrorHandlerMixin,
    ConfigCheckerMixin,
    AppSecurityMixin,
    ProjectLoaderMixin,
)


class ProjectAPI(
    RBACErrorHandlerMixin,
    ProjectLoaderMixin,
):

    def __init__(self, app=None, **kwargs):
        super().__init__()
        self.security = None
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
        self.load_project(app)
        rest_api = self._rest_api
        rest_api.title = app.config["PIGAL_PROJECT_NAME"] + " API"
        rest_api.version = app.config["PIGAL_PROJECT_VERSION"]
        app.register_blueprint(self.blueprint)
        app.jinja_env.globals.update(api=self)
        app.extensions["api"] = self

    def load_project(self, app):
        self.init_project_dir(app)
        self._load_namespaces(app)
        self._load_security()

    def _load_namespaces(self, app):
        for ns in self.find_instances("domains.*/resources", APINamespace):
            self.add_namespace(ns)
            app.logger.info(f"Register api namespace: {ns.name}")

    def _load_security(self):
        security_path = "domains/auth/services"
        security_classes = self.find_subclasses(security_path, AppSecurityMixin)
        if len(security_classes) > 0:
            security_cls = security_classes[0]
            self.security = security_cls()

    def add_namespace(self, ns):
        self._rest_api.add_namespace(ns, path=ns.path)

    def signal(self, name):
        return self._event_bus.signal(name)


class ProjectUI(
    RBACErrorHandlerMixin,
    ConfigCheckerMixin,
    ProjectLoaderMixin,
):

    required_config = (
        "PIGAL_PROJECT_NAME",
        "PIGAL_PROJECT_VERSION",
    )

    def __init__(self, app=None):
        super().__init__()
        self.init_error_handlers()
        self.Blueprint = UIBlueprint
        self.navigation = UINavigation()
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        app.extensions["ui"] = self
        self.check_config(app.config)
        self.load_project(app)
        self._prepare_navigation(app)

    def _prepare_navigation(self, app):
        nav = self.navigation
        nav.build_navigation()
        nav.build_menus()
        app.jinja_env.globals.update(ui=self)

    def load_project(self, app):
        self.init_project_dir(app)
        self.load_domains("domains.*/navigation")
        for bp in self.find_instances("domains.*/pages", UIBlueprint):
            app.register_blueprint(bp)
            app.logger.info(f"Register ui pages: {bp.name}")

    def visible_menu(self, root):
        return self.navigation.visible_menu(root)

    def add_menu(self, id, label=None, to=None):
        self.navigation.add_menu(id, label=label, to=to)

    def add_link(self, id, label=None, to=None, endpoint=None, url=None):
        self.navigation.add_link(id, label=label, to=to, endpoint=endpoint, url=url)


class ProjectDB(
    ConfigCheckerMixin,
    ProjectLoaderMixin,
    SQLAlchemy,
):

    ModelView = DBModelView
    required_config = (
        "PIGAL_PROJECT_NAME",
        "PIGAL_DB_URI_TEMPLATE",
        "PIGAL_DB_SECURITY_PATH",
        "PIGAL_DB_SECURITY_KEY",
        "PIGAL_DB_ROOT_PASSWORD",
    )

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("model_class", DBModel)
        super().__init__(*args, **kwargs)
        self.admin = DBAdmin()
        self.security = DBSecurity()
        self.security_view = DBSecurityView()

    def init_app(self, app):
        app.logger.debug("looking for databases...")
        app.extensions["db"] = self
        app.jinja_env.globals.update(db=self)
        self.check_config(app.config)
        self.init_project_dir(app)
        self.security.init_app(app)
        self._prepare_default_db(app)
        self._prepare_domains_db(app)
        self._configure_db_security(app.config)
        self._configure_db_admin()
        self.admin.init_app(app)
        super().init_app(app)

    def _configure_db_security(self, config):
        pwd = config["PIGAL_DB_ROOT_PASSWORD"]
        security = self.security
        security.create_user("root", pwd)
        self.admin.add_view(self.security_view)

    def _prepare_default_db(self, app):
        uri = self._prepare_uri(app, "default")
        app.config["SQLALCHEMY_DATABASE_URI"] = uri
        app.logger.debug(f"Prepare database: default => {uri}")

    def _prepare_domains_db(self, app):
        bind_keys = {}
        for module_name in self.load_domains("domains.*/models"):
            module_id = re.search(r"^domains\.(.+)\.models$", module_name).group(1)
            uri = self._prepare_uri(app, module_id)
            bind_keys[module_id] = uri
            app.logger.debug(f"Prepare database: {module_id} => {uri}")
        app.config["SQLALCHEMY_BINDS"] = bind_keys

    def _configure_db_admin(self):
        for view_cls in self.find_subclasses("domains.*/admin", self.ModelView):
            view = view_cls(view_cls.model, self.session)
            self.admin.add_view(view)

    def _prepare_uri(self, app, module_id):
        project_dir = self.project_dir
        uri_template = app.config["PIGAL_DB_URI_TEMPLATE"]
        uri_args = {"project_dir": project_dir, "module_id": module_id}
        return uri_template.format_map(uri_args)

    def add_view(self, view):
        self.admin.add_view(view)
