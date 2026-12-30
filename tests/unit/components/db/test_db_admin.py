import pytest
from unittest.mock import MagicMock
from pigal_flask.components.db import DBAdmin


# ----------------------------------------------------
#  HIERARCHY
# ----------------------------------------------------


def test_is_admin_subclass():
    # Given
    from flask_admin import Admin

    # When / Then
    assert issubclass(DBAdmin, Admin)


# ----------------------------------------------------
#  BEHAVIORS
# ----------------------------------------------------


@pytest.fixture
def admin():
    # Given
    return DBAdmin()


def test_init_app_sets_admin_name(admin):
    # Given
    app = MagicMock()
    app.config = {"PIGAL_PROJECT_NAME": "MyDomain"}

    # When
    admin.init_app(app)

    # Then
    assert admin.name == "MyDomain Admin"
