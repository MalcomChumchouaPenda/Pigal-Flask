from unittest.mock import MagicMock
import pytest
from flask_sqlalchemy import SQLAlchemy
from pigal_flask.extensions import ProjectDB
from pigal_flask.components import ProjectLoaderMixin


def test_is_sqlachemy_instance():
    assert issubclass(ProjectDB, SQLAlchemy)


def test_uses_project_loader_mixin():
    assert issubclass(ProjectDB, ProjectLoaderMixin)


@pytest.fixture
def app():
    # Given
    app = MagicMock()
    app.config = {}
    return app


@pytest.fixture
def db():
    # Given
    db = ProjectDB()
    db.load_project = MagicMock()
    return db


@pytest.mark.parametrize(
    "uri_template",
    [
        "sqlite:///{project_dir}/{module_id}.db",
        "sqlite:///{project_dir}/test_{module_id}.db",
        "sqlite:///{project_dir}/{module_id}_test.db",
    ],
)
def test_creates_default_sqlalchemy_uri(app, db, uri_template):
    # Given
    app.config["PIGAL_DB_URI_TEMPLATE"] = uri_template
    registry = MagicMock(project_dir="C:/demo", models={})
    db.load_project.return_value = registry

    # When
    db.init_app(app)

    # Then
    kwargs = {"project_dir": "C:/demo", "module_id": "default"}
    assert uri_template.format_map(kwargs) == app.config["SQLALCHEMY_DATABASE_URI"]


@pytest.mark.parametrize(
    "uri_template",
    [
        "sqlite:///{project_dir}/{module_id}.db",
        "sqlite:///{project_dir}/test_{module_id}.db",
        "sqlite:///{project_dir}/{module_id}_test.db",
    ],
)
def test_creates_sqlalchemy_binds_by_module_models(app, db, uri_template):
    # Given
    app.config["PIGAL_DB_URI_TEMPLATE"] = uri_template
    registry = MagicMock(project_dir="C:/demo", models={"any": object()})
    db.load_project.return_value = registry

    # When
    db.init_app(app)

    # Then
    kwargs = {"project_dir": "C:/demo", "module_id": "any"}
    assert uri_template.format_map(kwargs) == app.config["SQLALCHEMY_BINDS"]["any"]


def test_provides_model_class_which_generated_attrs(db):
    # When
    class Person(db.Model):
        __module__ = "modules.demo.models"
        id = db.Column(db.Integer, primary_key=True)

    # Then
    assert Person.__tablename__ == "demo_person"
    assert Person.__bind_key__ == "demo"
