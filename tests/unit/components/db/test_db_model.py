import pytest
from flask_sqlalchemy import SQLAlchemy
from pigal_flask.components.db import DBModel

# ---------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_extends_declarative_base():
    # Given
    from sqlalchemy.orm import DeclarativeBase

    # When / Then
    assert issubclass(DBModel, DeclarativeBase)


def test_extends_declarative_base():
    # Given
    from pigal_flask.mixins import NameProviderMixin

    # When / Then
    assert issubclass(DBModel, NameProviderMixin)


# ---------------------------------------------------
#  PROPERTIES
# ----------------------------------------------------


@pytest.fixture
def db():
    return SQLAlchemy()


def test_uses_generated_bind_key_from_module(db):
    # When
    class AModel(DBModel):
        __module__ = "domains.my_demo.models"
        id = db.Column(db.Integer, primary_key=True)

    # Then
    assert AModel.__bind_key__ == "my_demo"


def test_uses_generated_tablename_from_module(db):
    # When
    class BModel(DBModel):
        __module__ = "domains.my_demo.models"
        id = db.Column(db.Integer, primary_key=True)

    # Then
    assert BModel.__tablename__ == "my_demo_b_model"


def test_can_use_explicit_tablename(db):
    # When
    class CModel(DBModel):
        __module__ = "domains.my_demo.models"
        __tablename__ = "customs"
        id = db.Column(db.Integer, primary_key=True)

    # Then
    assert CModel.__tablename__ == "customs"


def test_can_use_explicit_bind_key(db):
    # When
    class DModel(DBModel):
        __module__ = "domains.my_demo.models"
        __bind_key__ = "custom"
        id = db.Column(db.Integer, primary_key=True)

    # Then
    assert DModel.__bind_key__ == "custom"
