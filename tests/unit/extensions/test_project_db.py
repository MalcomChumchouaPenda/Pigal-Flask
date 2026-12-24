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
    from pigal_flask.interfaces import ConfigCheckerMixin

    # Then
    assert issubclass(ProjectDB, ConfigCheckerMixin)


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


def test_cannot_be_instantiated_without_registry():
    # Given / When / Then
    with pytest.raises(TypeError, match="registry"):
        ProjectDB()


def test_has_required_config():
    # Given / When / Then
    assert ProjectDB.required_config == ("PIGAL_DB_URI_TEMPLATE",)


@pytest.fixture
def registry():
    # Given
    return MagicMock(project_dir="C:/demo")


@pytest.fixture
def db(registry):
    # Given
    return ProjectDB(registry)


def test_has_registry(db, registry):
    # When / Then
    assert db.registry is registry


def test_provides_model_class_which_generated_attrs(db):
    # When
    class Person(db.Model):
        __module__ = "modules.demo.models"
        id = db.Column(db.Integer, primary_key=True)

    # Then
    assert Person.__tablename__ == "demo_person"
    assert Person.__bind_key__ == "demo"


# ----------------------------------------------------
#  BEHAVIORS
# ----------------------------------------------------


@pytest.fixture
def app():
    # Given
    app = MagicMock()
    app.config = {"PIGAL_DB_URI_TEMPLATE": "sqlite:///:memory:"}
    return app


@pytest.fixture
def db_before_init(db):
    # Given
    db.check_config = MagicMock()
    return db


def test_init_app_checks_app_config(app, db_before_init):
    # Given
    db = db_before_init

    # When
    db.init_app(app)

    # Then
    db.check_config.assert_called_with(app.config)


def test_init_app_loads_models_files(app, db_before_init, registry):
    # Given
    db = db_before_init

    # When
    db.init_app(app)

    # Then
    registry.load_modules.assert_any_call("modules.*/models")


def test_init_app_loads_admins_files(app, db_before_init, registry):
    # Given
    db = db_before_init

    # When
    db.init_app(app)

    # Then
    registry.load_modules.assert_any_call("modules.*/admin")


def test_init_app_creates_sqlalchemy_database_uri(app, db_before_init):
    # Given
    db = db_before_init
    app.config["PIGAL_DB_URI_TEMPLATE"] = "sqlite:///{project_dir}/{module_id}.db"

    # When
    db.init_app(app)

    # Then
    assert app.config["SQLALCHEMY_DATABASE_URI"] == "sqlite:///C:/demo/default.db"


def test_init_app_creates_sqlalchemy_binds_by_module(app, db_before_init, registry):
    # Given
    db = db_before_init
    registry = db.registry
    registry.load_modules.return_value = ["modules.any.models"]
    app.config["PIGAL_DB_URI_TEMPLATE"] = "sqlite:///{project_dir}/{module_id}.db"

    # When
    db.init_app(app)

    # Then
    assert app.config["SQLALCHEMY_BINDS"]["any"] == "sqlite:///C:/demo/any.db"
