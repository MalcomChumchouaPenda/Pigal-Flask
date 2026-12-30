import pytest
from flask import Flask
from pigal_flask.extensions import ProjectUI, ProjectAPI
from pigal_flask.mixins import AppSecurityMixin


class FakeAppSecurity(AppSecurityMixin):

    def __init__(self):
        super().__init__()
        self._identity = None
        self._store = {}

    def create_default_user(self, user_id, password, **kwargs):
        user = dict(id=user_id, pwd=password, roles=[], permissions=[])
        self._store[user_id] = user

    def create_default_role(self, role_id, **kwargs):
        return super().create_default_role(role_id, **kwargs)

    def create_default_permission(self, permission_id, **kwargs):
        return super().create_default_permission(permission_id, **kwargs)

    def create_default_user(self, user_id, password, **kwargs):
        user = dict(id=user_id, pwd=password, roles=[], permissions=[])
        self._store[user_id] = user

    def get_user(self, user_id):
        return self._store[user_id]

    def assign_role(self, user, role_name):
        user["roles"].append(role_name)
        return user

    def assign_permission(self, user, permission):
        user["permissions"].append(permission)
        return user

    def login(self, credentials):
        user = self._store[credentials["user_id"]]
        self._identity = user

    def logout(self):
        self._identity = None

    def get_current_user(self):
        return self._identity

    def is_authenticated(self, user):
        return user is not None

    def has_role(self, user, role):
        return role in user["roles"]

    def has_permission(self, user, permission):
        return permission in user["permissions"]


@pytest.fixture
def api():
    # Given
    api = ProjectAPI()
    api.security = FakeAppSecurity()
    return api


@pytest.fixture
def ui():
    # Given
    return ProjectUI()


@pytest.fixture
def app(ui, api):
    # Given
    app = Flask(__name__)
    app.extensions["api"] = api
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
def user(api):
    # Given
    security = api.security
    security.create_default_user("user_1", "0000")
    user = security.get_user("user_1")
    user = security.assign_role(user, "role_a")
    user = security.assign_role(user, "role_b")
    user = security.assign_permission(user, "do_x")
    user = security.assign_permission(user, "do_y")
    return user


def test_get_secured_page_if_authenticated_user(app, secured_bp, api, client, user):
    # Given
    @secured_bp.route("/hello")
    @secured_bp.require_login
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(secured_bp)
    credentials = dict(user_id=user["id"])
    api.security.login(credentials)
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


def test_get_secured_page_if_authorized_user(app, secured_bp, api, client, user):
    # Given
    @secured_bp.route("/hello")
    @secured_bp.accept_roles("role_a")
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(secured_bp)
    credentials = dict(user_id=user["id"])
    api.security.login(credentials)
    response = client.get("/demo/hello")

    # Then
    assert response.status_code == 200
    assert response.data == b"Hello World"


def test_get_error_page_if_unauthorized_user(app, secured_bp, api, client, user):
    # Given
    @secured_bp.route("/hello")
    @secured_bp.accept_roles("role_c")
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(secured_bp)
    credentials = dict(user_id=user["id"])
    api.security.login(credentials)
    response = client.get("/demo/hello")

    # Then
    assert response.status_code == 200
    assert response.data == b"Insufficient privileges"


def test_get_error_page_if_insufficient_permissions(
    app,
    secured_bp,
    api,
    client,
    user,
):
    # Given
    @secured_bp.route("/hello")
    @secured_bp.accept_permissions("do_z")
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(secured_bp)
    credentials = dict(user_id=user["id"])
    api.security.login(credentials)
    response = client.get("/demo/hello")

    # Then
    assert response.status_code == 200
    assert response.data == b"Insufficient privileges"
