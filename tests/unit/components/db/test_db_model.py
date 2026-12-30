import pytest
from flask_sqlalchemy import SQLAlchemy
from pigal_flask.components.db import DBModel


def test_extends_declarative_base():
    # Given
    from sqlalchemy.orm import DeclarativeBase

    # When / Then
    assert issubclass(DBModel, DeclarativeBase)


@pytest.fixture(scope="module")
def person_cls():
    # Given
    db = SQLAlchemy()

    # When
    class Person(DBModel):
        __module__ = "domains.my_demo.models"
        id = db.Column(db.Integer, primary_key=True)

    return Person


def test_generates_bind_key_from_module_path(person_cls):
    # Then
    assert person_cls.__bind_key__ == "my_demo"


def test_generates_tablename_from_module_and_class_name(person_cls):
    # Then
    assert person_cls.__tablename__ == "my_demo_person"
