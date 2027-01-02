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
    from pigal_flask.mixins import ProjectCheckerMixin

    # Then
    assert issubclass(ProjectDB, ProjectCheckerMixin)


def test_extends_project_loader_mixin():
    # Given
    from pigal_flask.mixins import ProjectLoaderMixin

    # Then
    assert issubclass(ProjectDB, ProjectLoaderMixin)


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


class FakeDBAuthentication:
    pass


class FakeDBAuthenticationView:
    pass


class FakeAdmin:
    pass


@pytest.fixture
def before_instanciation(monkeypatch):
    # Given
    root = "pigal_flask.extensions"
    monkeypatch.setattr(root + ".Admin", FakeAdmin)
    monkeypatch.setattr(root + ".DBAuthentication", FakeDBAuthentication)
    monkeypatch.setattr(root + ".DBAuthenticationView", FakeDBAuthenticationView)


@pytest.fixture
def db(before_instanciation):
    # Given
    before_instanciation
    return ProjectDB()


def test_has_db_admin(db):
    # When / Then
    assert isinstance(db.admin, FakeAdmin)


def test_has_db_authentication(db):
    # When / Then
    assert isinstance(db.authentication, FakeDBAuthentication)


def test_has_db_authentication_view(db):
    # When / Then
    assert isinstance(db.authentication_view, FakeDBAuthenticationView)


def test_exposes_current_user_from_db_authentication(db):
    # Given
    db.authentication = MagicMock()

    # When
    user = db.current_user

    # Then
    assert user is db.authentication.get_current_user()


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


def test_create_defaults_loads_defaults_files(db):
    # Given
    db.load_domain_modules = MagicMock()

    # When
    db.create_defaults()

    # Then
    db.load_domain_modules.assert_any_call("domains.*/defaults")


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
#  DB URI PREPARATION
# ----------------------------------------------------


@pytest.fixture
def app():
    # Given
    app = MagicMock()
    app.jinja_env.globals = {}
    app.extensions = {}
    app.config = {
        "PIGAL_PROJECT_NAME": "demo",
        "PIGAL_DB_URI_TEMPLATE": "sqlite:///{project_dir}/{module_id}.db",
        "PIGAL_DB_AUTHENTICATION_OPTIONS": {"foo": "bar"},
    }
    return app


@pytest.fixture
def db_before_uri(db):
    # Given
    db.project_dir = "C:/demo"
    db.find_domain_names = MagicMock(return_value=[])
    return db


def test_prepare_db_uri_creates_sqlalchemy_database_uri(app, db_before_uri):
    # Given
    db = db_before_uri

    # When
    db.prepare_db_uri(app)

    # Then
    assert app.config["SQLALCHEMY_DATABASE_URI"] == "sqlite:///C:/demo/default.db"


def test_prepare_db_uri_creates_sqlalchemy_binds_uri(app, db_before_uri):
    # Given
    db = db_before_uri
    db.find_domain_names.return_value = ["any"]

    # When
    db.prepare_db_uri(app)

    # Then
    assert app.config["SQLALCHEMY_BINDS"]["any"] == "sqlite:///C:/demo/any.db"


# ----------------------------------------------------
#  PROJECT LOADING
# ----------------------------------------------------


@pytest.fixture
def db_before_load(db):
    # Given
    db.admin = MagicMock()
    db.project_dir = "C:/demo"
    db.load_domain_modules = MagicMock(return_value=[])
    db.find_subclasses = MagicMock(return_value=[])
    return db


def test_load_project_loads_models_files(app, db_before_load):
    # Given
    db = db_before_load

    # When
    db.load_project(app)

    # Then
    db.load_domain_modules.assert_any_call("domains.*/models")


def test_load_project_finds_db_model_view_subclasses(app, db_before_load):
    # Given
    db = db_before_load

    # When
    db.load_project(app)

    # Then
    db.find_subclasses.assert_called_with("domains.*/admin", db.ModelView)


def test_load_project_creates_db_model_views_instances(app, db_before_load):
    # Given
    db = db_before_load
    view_cls = MagicMock()
    db.find_subclasses.return_value = [view_cls]

    # When
    db.load_project(app)

    # Then
    view_cls.assert_called_with(view_cls.model, db.session)


def test_load_project_adds_db_model_views_to_db_admin(app, db_before_load):
    # Given
    db = db_before_load
    admin = db.admin
    view_cls = MagicMock()
    db.find_subclasses.return_value = [view_cls]

    # When
    db.load_project(app)

    # Then
    admin.add_view.assert_any_call(view_cls.return_value)


# ----------------------------------------------------
#  SECURITY INITIATOR
# ----------------------------------------------------


@pytest.fixture
def db_not_secured(db):
    # Given
    db.admin = MagicMock()
    db.authentication = MagicMock()
    db.authentication_view = MagicMock()
    return db


def test_init_authentication_binds_authentication_view_to_admin(app, db_not_secured):
    # Given
    db = db_not_secured
    admin = db.admin
    authentication_view = db.authentication_view

    # When
    db.init_authentication(app)

    # Then
    admin.add_view.assert_any_call(authentication_view)


def test_init_authentication_calls_authentication_init_app(app, db_not_secured):
    # Given
    db = db_not_secured
    authentication = db.authentication

    # When
    db.init_authentication(app)

    # Then
    authentication.init_app.assert_called_with(app)


def test_init_authentication_calls_admin_init_app(app, db_not_secured):
    # Given
    db = db_not_secured
    admin = db.admin

    # When
    db.init_authentication(app)

    # Then
    admin.init_app.assert_called_once_with(app)


def test_init_authentication_sets_admin_name(app, db_not_secured):
    # Given
    app.config["PIGAL_PROJECT_NAME"] = "MyDomain"
    db = db_not_secured
    admin = db.admin

    # When
    db.init_authentication(app)

    # Then
    assert admin.name == "MyDomain Admin"


# ----------------------------------------------------
#  APP INITIATORS
# ----------------------------------------------------


@pytest.fixture
def db_before_init(db, app):
    # Given
    db.assert_config_exists = MagicMock()
    db.init_project_dir = MagicMock()
    db.prepare_db_uri = MagicMock()
    db.load_project = MagicMock()
    db.init_authentication = MagicMock()
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    return db


def test_init_app_checks_app_config(app, db_before_init):
    # Given
    db = db_before_init
    required = (
        "PIGAL_PROJECT_NAME",
        "PIGAL_DB_URI_TEMPLATE",
        "PIGAL_DB_AUTHENTICATION_OPTIONS",
    )

    # When
    db.init_app(app)

    # Then
    db.assert_config_exists.assert_called_with(app, required)


def test_init_app_inits_project_dir(app, db_before_init):
    # Given
    db = db_before_init

    # When
    db.init_app(app)

    # Then
    db.init_project_dir.assert_called_with(app)


def test_init_app_prepares_db_uri(app, db_before_init):
    # Given
    db = db_before_init

    # When
    db.init_app(app)

    # Then
    db.prepare_db_uri.assert_called_with(app)


def test_init_app_loads_project(app, db_before_init):
    # Given
    db = db_before_init

    # When
    db.init_app(app)

    # Then
    db.load_project.assert_called_with(app)


def test_init_app_inits_authentication(app, db_before_init):
    # Given
    db = db_before_init

    # When
    db.init_app(app)

    # Then
    db.init_authentication.assert_called_with(app)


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
