import pytest
from flask_sqlalchemy import SQLAlchemy
from pigal_flask.components import DBModelView


def test_extends_sqla_model_view():
    # Given
    from flask_admin.contrib.sqla import ModelView

    # When / Then
    assert issubclass(DBModelView, ModelView)


@pytest.fixture(scope="module")
def db():
    # Given
    return SQLAlchemy()


def test_generates_category_from_bind_key(db):
    # Given
    class Person(db.Model):
        __bind_key__ = "my_demo"
        id = db.Column(db.Integer, primary_key=True)

    # When
    view = DBModelView(Person, db.session)

    # Then
    assert view.category == "my_demo"
