import pytest
from unittest.mock import MagicMock
from flask import Flask
from pigal_flask.extensions import ProjectDB


@pytest.fixture(scope="module")
def db(tmp_path_factory):
    # Given
    registry = MagicMock()
    registry.project_dir = tmp_path_factory.mktemp("test")
    (registry.project_dir / "databases").mkdir(parents=True)
    db = ProjectDB(registry)

    class Item(db.Model):
        id = db.Column(db.Integer, primary_key=True)

    db.add_view(db.ModelView(Item, db.session))
    return db


@pytest.fixture(scope="module")
def app(db):
    # Given
    app = Flask(__name__)
    app.config.update(
        PIGAL_PROJECT_NAME="demo",
        PIGAL_DB_URI_TEMPLATE="sqlite:///:memory:",
        PIGAL_DB_SECURITY_PATH="{project_dir}/databases/.dbstore",
        PIGAL_DB_SECURITY_KEY="my-secret",
        PIGAL_DB_ROOT_PASSWORD="admin",
    )
    db.init_app(app)
    with app.app_context():
        db.create_all()
    return app


@pytest.fixture(scope="module")
def client(app):
    # Given
    return app.test_client()


def test_get_admin_page(client):
    # When
    response = client.get("/admin/")

    # Then
    print(response.data)
    assert response.status_code == 200


def test_get_model_page_if_authenticated_user(db, client):
    # Given
    db.security.create_user("admin", "admin")
    db.security.login({"user_id": "admin", "password": "admin"})

    # When
    response = client.get("/admin/item/")

    # Then
    assert response.status_code == 200


def test_get_login_page_if_unauthenticated_user(db, client):
    # Given
    db.security.logout()

    # When
    response = client.get("/admin/item/")

    # Then
    assert response.status_code == 302


def test_get_login_page_if_invalid_password(db, client):
    # Given
    db.security.create_user("admin", "admin")
    db.security.login({"user_id": "admin", "password": "fake"})

    # When
    response = client.get("/admin/item/")

    # Then
    assert response.status_code == 302
