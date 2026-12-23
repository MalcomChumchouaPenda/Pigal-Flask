import re
import warnings
from flask import Blueprint
from flask_restx import Api, Resource, fields
from flask_sqlalchemy import SQLAlchemy
from flask_sqlalchemy.model import Model
from flask_sqlalchemy.query import Query
from sqlalchemy.exc import SAWarning
from .interfaces import RBACErrorHandlerMixin
from .utils import tablename, bind_key
from .exceptions import InvalidAppConfig
from .internals import (
    UINavigation,
    UIBlueprint,
    DBAdmin,
    APINamespace,
)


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
        self._check_config(app.config)
        self.admin.init_app(app)
        if self.registry:
            self.load_project(app, self.registry)
        self._prepare_navigation(app)

    def _check_config(self, config):
        missing = []
        for name in self.REQUIRED_CONFIG:
            if name not in config:
                missing.append(f"'{name}' is missing in app.config")
        if len(missing) > 0:
            raise InvalidAppConfig("\n".join(missing))

    def _prepare_navigation(self, app):
        nav = self.navigation
        nav.build_navigation()
        nav.build_menus()
        app.jinja_env.globals.update(menus=nav.menus)

    def load_project(self, app, registry):
        registry.load_modules("modules.*/navigation")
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
