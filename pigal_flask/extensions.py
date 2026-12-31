from blinker import Namespace
from flask import Blueprint, request, current_app
from flask_restx import Api, Resource, fields
from flask_sqlalchemy import SQLAlchemy
from .components.ui import UITheme, UINavigation, UIBlueprint
from .components.api import APINamespace, APIService
from .components.db import DBAdmin, DBModel, DBModelView, DBSecurityView, DBSecurity
from .mixins import (
    RBACErrorHandlerMixin,
    ConfigCheckerMixin,
    AppSecurityMixin,
    ProjectLoaderMixin,
)


class ProjectAPI(RBACErrorHandlerMixin, ProjectLoaderMixin):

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

    @property
    def current_user(self):
        return self.security.get_current_user()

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


class ProjectUI(RBACErrorHandlerMixin, ConfigCheckerMixin, ProjectLoaderMixin):

    required_config = (
        "PIGAL_PROJECT_NAME",
        "PIGAL_PROJECT_VERSION",
    )

    def __init__(self, app=None, default_theme="base"):
        super().__init__()
        self.default_theme = default_theme
        self.available_themes = {}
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
        self.__load_domains_components(app)
        self.__load_themes(app)

    def __load_themes(self, app):
        available = self.available_themes
        for theme_cls in self.find_subclasses("themes.*/theme", UITheme):
            app.register_blueprint(theme_cls())
            app.logger.info(f"Register ui themes: {theme_cls.name}")
            theme_name = theme_cls.name
            for layout_name, file_name in theme_cls.layouts.items():
                key = theme_name, layout_name
                available[key] = f"{theme_name}/{file_name}"

    def __load_domains_components(self, app):
        self.load_domain_modules("domains.*/navigation")
        for bp in self.find_instances("domains.*/pages", UIBlueprint):
            app.register_blueprint(bp)
            app.logger.info(f"Register ui pages: {bp.name}")

    def visible_menus(self, nav):
        return self.navigation.visible_menus(nav)

    def add_menu(self, id, label=None, to=None):
        self.navigation.add_menu(id, label=label, to=to)

    def add_link(self, id, label=None, to=None, endpoint=None, url=None):
        self.navigation.add_link(id, label=label, to=to, endpoint=endpoint, url=url)

    def layout(self, name, theme=None):
        available = self.available_themes
        specific_layout = available.get((theme, name))
        if specific_layout:
            return specific_layout

        bp = current_app.blueprints.get(request.blueprint)
        if bp is not None:
            theme = bp.default_theme
            domain_layout = available.get((theme, name))
            if domain_layout:
                return domain_layout

        theme = self.default_theme
        project_layout = available.get((theme, name))
        return project_layout


class ProjectDB(ConfigCheckerMixin, ProjectLoaderMixin, SQLAlchemy):

    ModelView = DBModelView
    required_config = (
        "PIGAL_PROJECT_NAME",
        "PIGAL_DB_URI_TEMPLATE",
        "PIGAL_DB_SECURITY_OPTIONS",
    )

    def __init__(self, *args, **kwargs):
        self.admin = DBAdmin()
        self.security = DBSecurity()
        self.security_view = DBSecurityView()
        kwargs.setdefault("model_class", DBModel)
        super().__init__(*args, **kwargs)

    @property
    def current_user(self):
        return self.security.get_current_user()

    def init_app(self, app):
        app.logger.debug("looking for databases...")
        app.extensions["db"] = self
        app.jinja_env.globals.update(db=self)
        self.check_config(app.config)
        self.init_project_dir(app)
        self.prepare_db_uri(app)
        super().init_app(app)
        self.load_project(app)
        self.init_security(app)

    def init_security(self, app):
        security = self.security
        security.init_app(app)
        admin = self.admin
        admin.add_view(self.security_view)
        admin.init_app(app)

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
