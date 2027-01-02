from blinker import Namespace
from werkzeug.utils import import_string
from flask import Blueprint
from flask_admin import Admin
from flask_sqlalchemy import SQLAlchemy
from flask_restx import Api, Resource, fields
from .components.ui import UIThemeSolver, UINavigation, UIBlueprint
from .components.api import APINamespace, APIService
from .components.db import (
    DBModel,
    DBModelView,
    DBSecurityView,
    DBSecurity,
)
from .mixins import (
    HTTPErrorHandlerMixin,
    RBACErrorHandlerMixin,
    ProjectCheckerMixin,
    DBSecurityMixin,
    AppSecurityMixin,
    ProjectLoaderMixin,
)


class ProjectAPI(RBACErrorHandlerMixin, ProjectCheckerMixin, ProjectLoaderMixin):

    REQUIRED_CONFIG = (
        "PIGAL_APP_SECURITY_CLASS",
        "PIGAL_APP_SECURITY_OPTIONS",
    )

    def __init__(self, app=None, **kwargs):
        super().__init__()
        self.security = None
        self.init_rbac_error_handlers()
        self.Service = APIService
        self.Namespace = APINamespace
        self.Resource = Resource
        self.fields = fields
        self.blueprint = Blueprint("api", __name__, url_prefix="/api")
        self._rest_api = Api(self.blueprint, **kwargs)
        self._event_bus = Namespace()
        if app is not None:
            self.init_app(app)

    @property
    def current_user(self):
        return self.security.get_current_user()

    def init_app(self, app):
        self.assert_config_exists(app, self.REQUIRED_CONFIG)
        self.load_project(app)
        rest_api = self._rest_api
        rest_api.title = app.config["PIGAL_PROJECT_NAME"] + " API"
        rest_api.version = app.config["PIGAL_PROJECT_VERSION"]
        app.register_blueprint(self.blueprint)
        app.jinja_env.globals.update(api=self)
        app.extensions["api"] = self

    def load_project(self, app):
        self.init_project_dir(app)
        self.load_namespaces(app)
        self.init_security(app)

    def load_namespaces(self, app):
        for ns in self.find_instances("domains.*/resources", APINamespace):
            self.add_namespace(ns)
            app.logger.info(f"Register api namespace: {ns.name}")

    def init_security(self, app):
        classname = app.config["PIGAL_APP_SECURITY_CLASS"]
        options = app.config["PIGAL_APP_SECURITY_OPTIONS"]
        security_cls = import_string(classname)
        security = security_cls()
        security.init_project_dir(app)
        security.init_security_options(options)
        self.security = security

    def load_security(self, app):
        service_path = "domains/auth/services"
        service_classes = self.find_subclasses(service_path, AppSecurityMixin)
        if len(service_classes) > 0:
            service_cls = service_classes[0]
            self.security = service_cls()

    def add_namespace(self, ns):
        self._rest_api.add_namespace(ns, path=ns.path)

    def signal(self, name):
        return self._event_bus.signal(name)


class ProjectUI(
    HTTPErrorHandlerMixin,
    RBACErrorHandlerMixin,
    ProjectCheckerMixin,
    ProjectLoaderMixin,
):

    REQUIRED_CONFIG = (
        "PIGAL_PROJECT_NAME",
        "PIGAL_PROJECT_VERSION",
    )

    def __init__(self, app=None, default_theme=None):
        super().__init__()
        self.init_http_error_handlers()
        self.init_rbac_error_handlers()
        self.Blueprint = UIBlueprint
        self.navigation = UINavigation()
        self.theme_solver = UIThemeSolver()
        if default_theme is not None:
            self.default_theme = default_theme
        if app is not None:
            self.init_app(app)

    @property
    def default_theme(self):
        return self.theme_solver.default_themes.get("ui")

    @default_theme.setter
    def default_theme(self, theme):
        self.theme_solver.default_themes["ui"] = theme

    def init_app(self, app):
        app.extensions["ui"] = self
        app.jinja_env.globals.update(ui=self)
        self.assert_config_exists(app, self.REQUIRED_CONFIG)
        self.load_project(app)
        self.navigation.init_app(app)
        self.theme_solver.init_app(app)
        self.register_http_error_handlers(app)

    def load_project(self, app):
        solver = self.theme_solver
        self.init_project_dir(app)
        for bp in self.find_instances("domains.*/pages", UIBlueprint):
            if hasattr(bp, "default_theme") and bp.default_theme is not None:
                solver.default_themes[bp.name] = bp.default_theme
            app.register_blueprint(bp)
            app.logger.info(f"Register ui pages: {bp.name}")

    def visible_menus(self, nav):
        return self.navigation.visible_menus(nav)

    def add_menu(self, id, label=None, to=None):
        self.navigation.add_menu(id, label=label, to=to)

    def add_link(self, id, label=None, to=None, endpoint=None, url=None):
        self.navigation.add_link(id, label=label, to=to, endpoint=endpoint, url=url)

    def layout(self, name, theme=None):
        return self.theme_solver.layout(name, theme=theme)


class ProjectDB(ProjectCheckerMixin, ProjectLoaderMixin, SQLAlchemy):

    ModelView = DBModelView
    REQUIRED_CONFIG = (
        "PIGAL_PROJECT_NAME",
        "PIGAL_DB_URI_TEMPLATE",
        "PIGAL_DB_SECURITY_CLASS",
        "PIGAL_DB_SECURITY_OPTIONS",
        "PIGAL_DB_SECURITY_VIEW_CLASS",
    )

    def __init__(self, *args, **kwargs):
        self.admin = Admin()
        self.security = None
        self.security_view = None
        kwargs.setdefault("model_class", DBModel)
        super().__init__(*args, **kwargs)

    @property
    def current_user(self):
        return self.security.get_current_user()

    def init_app(self, app):
        app.logger.debug("looking for databases...")
        app.extensions["db"] = self
        app.jinja_env.globals.update(db=self)
        self.assert_config_exists(app, self.REQUIRED_CONFIG)
        self.init_project_dir(app)
        self.prepare_db_uri(app)
        super().init_app(app)
        self.load_project(app)
        self.init_security(app)
        self.init_security_view(app)

    def init_security(self, app):
        classname = app.config["PIGAL_DB_SECURITY_CLASS"]
        options = app.config["PIGAL_DB_SECURITY_OPTIONS"]
        security_cls = import_string(classname)
        security = security_cls()
        security.init_project_dir(app)
        security.init_security_options(options)
        self.security = security

    def init_security_view(self, app):
        classname = app.config["PIGAL_DB_SECURITY_VIEW_CLASS"]
        view_cls = import_string(classname)
        view = view_cls()
        project_name = app.config["PIGAL_PROJECT_NAME"]
        self.admin.name = f"{project_name} Admin"
        self.admin.add_view(view)
        self.admin.init_app(app)
        self.security_view = view

    def prepare_db_uri(self, app):
        project_dir = self.project_dir
        uri_template = app.config["PIGAL_DB_URI_TEMPLATE"]
        uri_args = {"project_dir": project_dir, "module_id": "default"}
        uri = uri_template.format_map(uri_args)
        app.config["SQLALCHEMY_DATABASE_URI"] = uri
        app.logger.debug(f"Prepare database: default => {uri}")
        bind_keys = {}
        for module_id in self.find_domain_names():
            uri_args["module_id"] = module_id
            uri = uri_template.format_map(uri_args)
            bind_keys[module_id] = uri
            app.logger.debug(f"Prepare database: {module_id} => {uri}")
        app.config["SQLALCHEMY_BINDS"] = bind_keys

    def load_project(self, app):
        self.load_domain_modules("domains.*/models")
        for view_cls in self.find_subclasses("domains.*/admin", self.ModelView):
            view = view_cls(view_cls.model, self.session)
            self.admin.add_view(view)

    def add_view(self, view):
        self.admin.add_view(view)

    def create_defaults(self):
        self.load_domain_modules(("domains.*/defaults"))
