import pytest
from unittest.mock import MagicMock
from pigal_flask.extensions import ProjectDB

# ----------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_is_sqlachemy_instance():
    # Given
    from flask_sqlalchemy import SQLAlchemy

    # Then
    assert issubclass(ProjectDB, SQLAlchemy)


def test_is_config_checker_mixin():
    # Given
    from pigal_flask.mixins import ConfigCheckerMixin

    # Then
    assert issubclass(ProjectDB, ConfigCheckerMixin)


def test_extends_project_loader_mixin():
    # Given
    from pigal_flask.mixins import ProjectLoaderMixin

    # Then
    assert issubclass(ProjectDB, ProjectLoaderMixin)


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


class FakeDBAdmin:
    pass


class FakeDBSecurity:
    pass


class FakeDBSecurityView:
    pass


@pytest.fixture
def before_instanciation(monkeypatch):
    # Given
    monkeypatch.setattr("pigal_flask.extensions.DBAdmin", FakeDBAdmin)
    monkeypatch.setattr("pigal_flask.extensions.DBSecurity", FakeDBSecurity)
    monkeypatch.setattr("pigal_flask.extensions.DBSecurityView", FakeDBSecurityView)


def test_has_required_config():
    # Given / When / Then
    assert ProjectDB.required_config == (
        "PIGAL_PROJECT_NAME",
        "PIGAL_DB_URI_TEMPLATE",
        "PIGAL_DB_SECURITY_PATH",
        "PIGAL_DB_SECURITY_KEY",
        "PIGAL_DB_ROOT_PASSWORD",
    )


@pytest.fixture
def db(before_instanciation):
    # Given
    before_instanciation
    return ProjectDB()


def test_has_db_admin(db):
    # Then
    assert isinstance(db.admin, FakeDBAdmin)


def test_has_db_security(db):
    # Then
    assert isinstance(db.security, FakeDBSecurity)


def test_has_db_security_view(db):
    # Then
    assert isinstance(db.security_view, FakeDBSecurityView)


# ----------------------------------------------------
#   EXTENDED COMPONENTS
# ----------------------------------------------------


def test_provides_model_class_which_generated_attrs(db):
    # When
    class Person(db.Model):
        __module__ = "domains.demo.models"
        id = db.Column(db.Integer, primary_key=True)

    # Then
    assert Person.__tablename__ == "demo_person"
    assert Person.__bind_key__ == "demo"


def test_provides_model_view_class_which_generated_category(db):
    # Given
    class Person(db.Model):
        __module__ = "domains.my_demo.models"
        id = db.Column(db.Integer, primary_key=True)

    # When
    view = db.ModelView(Person, db.session)

    # Then
    assert view.category == "my_demo"


# ----------------------------------------------------
#   ADMIN VIEWS
# ----------------------------------------------------


def test_add_view_uses_db_admin(db):
    # Given
    view = MagicMock()
    admin = MagicMock()
    db.admin = admin

    # When
    db.add_view(view)

    # Then
    admin.add_view.assert_called_with(view)


# ----------------------------------------------------
#  APP INITIATORS
# ----------------------------------------------------


@pytest.fixture
def db_before_init(db):
    # Given
    db.admin = MagicMock()
    db.security = MagicMock()
    db.security_view = MagicMock()
    db.check_config = MagicMock()
    db.project_dir = "C:/demo"
    db.init_project_dir = MagicMock()
    db.load_domains = MagicMock(return_value=[])
    db.find_instances = MagicMock(return_value=[])
    db.find_subclasses = MagicMock(return_value=[])
    return db


@pytest.fixture
def app():
    # Given
    app = MagicMock()
    app.jinja_env.globals = {}
    app.extensions = {}
    app.config = {
        "PIGAL_PROJECT_NAME": "demo",
        "PIGAL_DB_URI_TEMPLATE": "sqlite:///:memory:",
        "PIGAL_DB_SECURITY_PATH": "/databases/.dbstore",
        "PIGAL_DB_SECURITY_KEY": "my-secret",
        "PIGAL_DB_ROOT_PASSWORD": "admin",
    }
    return app


def test_init_app_checks_app_config(app, db_before_init):
    # Given
    db = db_before_init

    # When
    db.init_app(app)

    # Then
    db.check_config.assert_called_with(app.config)


def test_init_app_inits_project_dir(app, db_before_init):
    # Given
    db = db_before_init

    # When
    db.init_app(app)

    # Then
    db.init_project_dir.assert_called_with(app)


def test_init_app_inits_security_with_app(app, db_before_init):
    # Given
    db = db_before_init

    # When
    db.init_app(app)

    # Then
    db.security.init_app.assert_called_with(app)


def test_init_app_loads_models_files(app, db_before_init):
    # Given
    db = db_before_init

    # When
    db.init_app(app)

    # Then
    db.load_domains.assert_any_call("domains.*/models")


def test_init_app_finds_db_model_view_subclasses(app, db_before_init):
    # Given
    db = db_before_init

    # When
    db.init_app(app)

    # Then
    db.find_subclasses.assert_called_with("domains.*/admin", db.ModelView)


def test_init_app_creates_db_model_views_instances(app, db_before_init):
    # Given
    db = db_before_init
    view_cls = MagicMock()
    db.find_subclasses.return_value = [view_cls]

    # When
    db.init_app(app)

    # Then
    view_cls.assert_called_with(view_cls.model, db.session)


def test_init_app_adds_db_model_views_to_db_admin(app, db_before_init):
    # Given
    db = db_before_init
    view_cls = MagicMock()
    db.find_subclasses.return_value = [view_cls]

    # When
    db.init_app(app)

    # Then
    db.admin.add_view.assert_any_call(view_cls.return_value)


def test_init_app_creates_sqlalchemy_database_uri(app, db_before_init):
    # Given
    db = db_before_init
    app.config["PIGAL_DB_URI_TEMPLATE"] = "sqlite:///{project_dir}/{module_id}.db"

    # When
    db.init_app(app)

    # Then
    assert app.config["SQLALCHEMY_DATABASE_URI"] == "sqlite:///C:/demo/default.db"


def test_init_app_creates_sqlalchemy_binds_by_module(app, db_before_init):
    # Given
    db = db_before_init
    db.load_domains.return_value = ["domains.any.models"]
    app.config["PIGAL_DB_URI_TEMPLATE"] = "sqlite:///{project_dir}/{module_id}.db"

    # When
    db.init_app(app)

    # Then
    assert app.config["SQLALCHEMY_BINDS"]["any"] == "sqlite:///C:/demo/any.db"


def test_init_app_creates_db_root_user(app, db_before_init):
    # Given
    db = db_before_init
    security = db.security
    password = app.config["PIGAL_DB_ROOT_PASSWORD"]

    # When
    db.init_app(app)

    # Then
    security.create_user.assert_called_with("root", password)


def test_init_app_adds_security_view_to_admin(app, db_before_init):
    # Given
    db = db_before_init
    admin = db.admin
    security_view = db.security_view

    # When
    db.init_app(app)

    # Then
    admin.add_view.assert_any_call(security_view)


def test_init_app_calls_db_admin_init_app(app, db_before_init):
    # Given
    db = db_before_init
    admin = db.admin

    # When
    db.init_app(app)

    # Then
    admin.init_app.assert_called_once_with(app)


def test_init_app_registers_db_as_extension(app, db_before_init):
    # Given
    db = db_before_init

    # When
    db.init_app(app)

    # Then
    assert app.extensions["db"] is db


def test_init_app_registers_db_into_jinja_env(app, db_before_init):
    # Given
    db = db_before_init

    # When
    db.init_app(app)

    # Then
    assert app.jinja_env.globals["db"] == db
