import pytest
from unittest.mock import MagicMock
from flask import Flask
from pigal_flask.extensions import ProjectDB
from pigal_flask.mixins import DBSecurityMixin


@pytest.fixture(scope="module")
def db():
    # Given
    registry = MagicMock()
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
    )
    db.init_app(app)
    print(app.extensions)
    with app.app_context():
        db.create_all()
    return app


@pytest.fixture(scope="module")
def client(app):
    # Given
    return app.test_client()


class FakeDBSecurity(DBSecurityMixin):

    def __init__(self):
        super().__init__()
        self._current = None
        self._passwords = {}

    def create_db_user(self, identifier, password):
        self._passwords[identifier] = password

    def login_db_user(self, identifier, password):
        if password == self._passwords.get(identifier):
            self._current = identifier
            return True

    def logout_db_user(self):
        self._current = None

    def get_db_user(self):
        return self._current

    def is_authenticated(self, user):
        return user is not None

    def on_unauthenticated(self):
        return "Login Please"


@pytest.fixture
def security(db):
    # Given
    security = FakeDBSecurity()
    db.security = security
    return security


@pytest.mark.usefixtures("security")
def test_get_admin_page(client):
    # When
    response = client.get("/admin/")

    # Then
    print(response.data)
    assert response.status_code == 200


def test_get_model_page_if_authenticated_user(security, client):
    # Given
    security.create_db_user("admin", "admin")
    security.login_db_user("admin", "admin")

    # When
    response = client.get("/admin/item/")

    # Then
    assert response.status_code == 200


def test_get_login_page_if_unauthenticated_user(security, client):
    # Given
    security.logout_db_user()

    # When
    response = client.get("/admin/item/")

    # Then
    print(response.data)
    assert response.data == b"Login Please"


def test_get_login_page_if_invalid_password(security, client):
    # Given
    security.create_db_user("admin", "admin")
    security.login_db_user("admin", "fake")

    # When
    response = client.get("/admin/item/")

    # Then
    assert response.data == b"Login Please"
