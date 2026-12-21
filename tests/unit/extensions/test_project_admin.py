from unittest.mock import MagicMock
import pytest
from flask_admin import Admin
from pigal_flask.extensions import ProjectAdmin
from pigal_flask.utils import ProjectLoaderMixin


def test_is_admin_subclass():
    assert issubclass(ProjectAdmin, Admin)

def test_uses_project_loader_mixin():
    assert issubclass(ProjectAdmin, ProjectLoaderMixin)


@pytest.fixture
def admin():
    # Given
    admin = ProjectAdmin()
    admin.load_project = MagicMock()
    return admin


@pytest.fixture
def app():
    # Given
    app = MagicMock()
    app.config = {"PIGAL_PROJECT_NAME":"MyModule"}
    return app



def test_init_app_loads_project(app, admin):
    # When
    admin.init_app(app)

    # Then
    admin.load_project.assert_called_once_with(app)


def test_init_app_sets_admin_name(app, admin):
    # When
    admin.init_app(app)

    # Then
    assert admin.name == "MyModule Admin"


