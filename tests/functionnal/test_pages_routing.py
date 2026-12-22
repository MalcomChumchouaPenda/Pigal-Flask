import pytest
from flask import Flask
from pigal_flask.extensions import ProjectUI
from pigal_flask.interfaces import RBACMixin


@pytest.fixture
def app():
    # Given
    return Flask(__name__)


@pytest.fixture
def client(app):
    # Given
    return app.test_client()


@pytest.fixture
def bp():
    # Given
    ui = ProjectUI()
    bp = ui.Blueprint("demo", __name__)
    return bp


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


class FakeRBAC(RBACMixin):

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

    def on_ui_unauthenticated_user(self):
        return "Please login"

    def on_ui_unauthorized_user(self):
        return "Insufficient privileges"

    def on_api_unauthenticated_user(self):
        pass

    def on_api_unauthorized_user(self):
        pass


@pytest.fixture
def secured_bp():
    # Given
    ui = ProjectUI()
    
    @ui.unauthenticated_handler
    def on_unauthenticated():
        return "Please login"
    

    @ui.access_denied_handler
    def on_access_denied():
        return "Insufficient privileges"
    
    bp = ui.Blueprint("demo", __name__)
    bp.rbac = FakeRBAC()
    bp.ui = ui
    return bp


@pytest.fixture
def user():
    return {
        "name": "user_1",
        "roles": ["role_a", "role_b"],
    }


def test_get_secured_page_if_authenticated_user(app, secured_bp, client, user):
    # Given
    @secured_bp.route("/hello")
    @secured_bp.require_login
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(secured_bp)
    secured_bp.rbac.login(user)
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


def test_get_secured_page_if_authorized_user(app, secured_bp, client, user):
    # Given
    @secured_bp.route("/hello")
    @secured_bp.accept_roles("role_a")
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(secured_bp)
    secured_bp.rbac.login(user)
    response = client.get("/demo/hello")

    # Then
    assert response.status_code == 200
    assert response.data == b"Hello World"


def test_get_error_page_if_unauthorized_user(app, secured_bp, client, user):
    # Given
    @secured_bp.route("/hello")
    @secured_bp.accept_roles("role_c")
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(secured_bp)
    secured_bp.rbac.login(user)
    response = client.get("/demo/hello")

    # Then
    assert response.status_code == 200
    assert response.data == b"Insufficient privileges"
