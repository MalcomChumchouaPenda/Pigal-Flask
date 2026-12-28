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


# ----------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


class FakeDBAdmin:
    pass


@pytest.fixture
def before_instanciation(monkeypatch):
    # Given
    monkeypatch.setattr("pigal_flask.extensions.DBAdmin", FakeDBAdmin)


def test_cannot_be_instantiated_without_registry():
    # Given / When / Then
    with pytest.raises(TypeError, match="registry"):
        ProjectDB()


def test_has_required_config():
    # Given / When / Then
    assert ProjectDB.required_config == (
        "PIGAL_PROJECT_NAME",
        "PIGAL_DB_URI_TEMPLATE",
    )


@pytest.fixture
def registry():
    # Given
    return MagicMock(project_dir="C:/demo")


@pytest.fixture
def db(registry, before_instanciation):
    # Given
    before_instanciation
    return ProjectDB(registry)


def test_has_registry(db, registry):
    # When / Then
    assert db.registry is registry


def test_has_db_admin(db):
    # Then
    assert isinstance(db.admin, FakeDBAdmin)


# ----------------------------------------------------
#   EXTENDED COMPONENTS
# ----------------------------------------------------


def test_provides_model_class_which_generated_attrs(db):
    # When
    class Person(db.Model):
        __module__ = "modules.demo.models"
        id = db.Column(db.Integer, primary_key=True)

    # Then
    assert Person.__tablename__ == "demo_person"
    assert Person.__bind_key__ == "demo"


def test_provides_model_view_class_which_generated_category(db):
    # Given
    class Person(db.Model):
        __module__ = "modules.my_demo.models"
        id = db.Column(db.Integer, primary_key=True)

    # When
    view = db.ModelView(Person, db.session)

    # Then
    assert view.category == "my_demo"


# ----------------------------------------------------
#   ADMIN VIEWS
# ----------------------------------------------------


def test_init_views_adds_login_view_to_db_admin(db, monkeypatch):
    # Given
    mock_cls = MagicMock()
    monkeypatch.setattr("pigal_flask.extensions.DBLoginView", mock_cls)
    admin = MagicMock()
    db.admin = admin

    # When
    db.init_views()

    # Then
    mock_cls.assert_called_once_with()
    admin.add_view.assert_called_with(mock_cls.return_value)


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
def app():
    # Given
    app = MagicMock()
    app.config = {
        "PIGAL_PROJECT_NAME": "demo",
        "PIGAL_DB_URI_TEMPLATE": "sqlite:///:memory:",
    }
    return app


@pytest.fixture
def db_before_init(db):
    # Given
    db.admin = MagicMock()
    db.init_views = MagicMock()
    db.check_config = MagicMock()
    return db


def test_init_app_checks_app_config(app, db_before_init):
    # Given
    db = db_before_init

    # When
    db.init_app(app)

    # Then
    db.check_config.assert_called_with(app.config)


def test_init_app_inits_views(app, db_before_init):
    # Given
    db = db_before_init

    # When
    db.init_app(app)

    # Then
    db.init_views.assert_called_with()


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


def test_init_app_calls_db_admin(app, db_before_init):
    # Given
    db = db_before_init

    # When
    db.init_app(app)

    # Then
    db.admin.init_app.assert_called_once_with(app)
