import pytest
from flask import Flask
from pigal_flask.extensions import ProjectUI
from pigal_flask.mixins import RBACServiceMixin


class FakeRBACService(RBACServiceMixin):

    def __init__(self):
        super().__init__()
        self._identity = None

    def login(self, user):
        self._identity = user

    def logout(self):
        self._identity = None

    def get_current_user(self):
        return self._identity

    def is_authenticated(self, user):
        return user is not None

    def has_roles(self, user, *roles):
        for role in roles:
            if role in user["roles"]:
                return True

    def has_permissions(self, user, *permissions):
        for permission in permissions:
            if permission in user["permissions"]:
                return True


@pytest.fixture
def rbac():
    # Given
    return FakeRBACService()


@pytest.fixture
def ui():
    # Given
    return ProjectUI()


@pytest.fixture
def app(ui, rbac):
    # Given
    app = Flask(__name__)
    app.extensions["rbac"] = rbac
    app.extensions["ui"] = ui
    return app


@pytest.fixture
def client(app):
    # Given
    return app.test_client()


@pytest.fixture
def bp(ui):
    # Given
    return ui.Blueprint("demo", __name__)


def test_get_basic_page(app, bp, client):
    # Given
    @bp.route("/hello")
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(bp)
    response = client.get("/demo/hello")

    # Then
    assert response.status_code == 200
    assert response.data == b"Hello World"


@pytest.fixture
def secured_bp(ui):
    # Given
    @ui.unauthenticated_handler
    def on_unauthenticated():
        return "Please login"

    @ui.access_denied_handler
    def on_access_denied():
        return "Insufficient privileges"

    bp = ui.Blueprint("demo", __name__)
    return bp


@pytest.fixture
def user():
    return {
        "name": "user_1",
        "roles": ["role_a", "role_b"],
        "permissions": ["do_x", "do_y"],
    }


def test_get_secured_page_if_authenticated_user(app, secured_bp, rbac, client, user):
    # Given
    @secured_bp.route("/hello")
    @secured_bp.require_login
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(secured_bp)
    rbac.login(user)
    response = client.get("/demo/hello")

    # Then
    assert response.status_code == 200
    assert response.data == b"Hello World"


def test_get_login_page_if_unauthenticated_user(app, secured_bp, client):
    # Given
    @secured_bp.route("/hello")
    @secured_bp.require_login
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(secured_bp)
    response = client.get("/demo/hello")

    # Then
    assert response.status_code == 200
    assert response.data == b"Please login"


def test_get_secured_page_if_authorized_user(app, secured_bp, rbac, client, user):
    # Given
    @secured_bp.route("/hello")
    @secured_bp.accept_roles("role_a")
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(secured_bp)
    rbac.login(user)
    response = client.get("/demo/hello")

    # Then
    assert response.status_code == 200
    assert response.data == b"Hello World"


def test_get_error_page_if_unauthorized_user(app, secured_bp, rbac, client, user):
    # Given
    @secured_bp.route("/hello")
    @secured_bp.accept_roles("role_c")
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(secured_bp)
    rbac.login(user)
    response = client.get("/demo/hello")

    # Then
    assert response.status_code == 200
    assert response.data == b"Insufficient privileges"


def test_get_error_page_if_insufficient_permissions(
    app, secured_bp, rbac, client, user
):
    # Given
    @secured_bp.route("/hello")
    @secured_bp.accept_permissions("do_z")
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(secured_bp)
    rbac.login(user)
    response = client.get("/demo/hello")

    # Then
    assert response.status_code == 200
    assert response.data == b"Insufficient privileges"
