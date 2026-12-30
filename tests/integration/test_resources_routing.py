import pytest
from flask import Flask
from pigal_flask.extensions import ProjectAPI
from pigal_flask.mixins import AppSecurityMixin


class FakeAppSecurity(AppSecurityMixin):

    def __init__(self):
        super().__init__()
        self._identity = None
        self._store = {}

    def create_user(self, user_id, password, **kwargs):
        user = dict(id=user_id, pwd=password, roles=[], permissions=[])
        self._store[user_id] = user

    def create_role(self, role_id, **kwargs):
        return super().create_role(role_id, **kwargs)

    def create_permission(self, permission_id, **kwargs):
        return super().create_permission(permission_id, **kwargs)

    def create_user(self, user_id, password, **kwargs):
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
def app(api):
    # Given
    app = Flask(__name__)
    app.extensions["api"] = api
    return app


@pytest.fixture
def client(app):
    # Given
    return app.test_client()


@pytest.fixture
def ns(api):
    # Given
    return api.Namespace("demo")


def test_get_basic_response(app, api, ns, client):
    # Given
    @ns.route("/hello")
    class HelloWorld(api.Resource):
        def get(self):
            return {"message": "Hello, World!"}

    # When
    api.add_namespace(ns)
    app.register_blueprint(api.blueprint)
    response = client.get("/api/demo/hello")

    # Then
    assert response.status_code == 200
    assert response.json == {"message": "Hello, World!"}


@pytest.fixture
def secured_ns(api):
    # Given
    @api.unauthenticated_handler
    def on_unauthenticated():
        return {"message": "unauthenticated"}, 401

    @api.access_denied_handler
    def on_access_denied():
        return {"message": "access denied"}, 403

    return api.Namespace("demo")


@pytest.fixture
def user(api):
    # Given
    security = api.security
    security.create_user("user_1", "0000")
    user = security.get_user("user_1")
    user = security.assign_role(user, "role_a")
    user = security.assign_role(user, "role_b")
    return user


def test_get_success_if_authenticated_user(app, api, secured_ns, client, user):
    # Given
    @secured_ns.route("/hello")
    class HelloWorld(api.Resource):
        @secured_ns.require_login
        def get(self):
            return {"message": "Hello, World!"}

    # When
    api.add_namespace(secured_ns)
    app.register_blueprint(api.blueprint)
    credentials = dict(user_id=user["id"])
    api.security.login(credentials)
    response = client.get("/api/demo/hello")

    # Then
    assert response.status_code == 200
    assert response.json == {"message": "Hello, World!"}


def test_get_error_reponse_if_unauthenticated_user(app, api, secured_ns, client):
    # Given
    @secured_ns.route("/hello")
    class HelloWorld(api.Resource):
        @secured_ns.require_login
        def get(self):
            return {"message": "Hello, World!"}

    # When
    api.add_namespace(secured_ns)
    app.register_blueprint(api.blueprint)
    response = client.get("/api/demo/hello")

    # Then
    assert response.status_code == 401
    assert response.json == {"message": "unauthenticated"}


def test_get_success_response_if_access(app, api, secured_ns, client, user):
    # Given
    @secured_ns.route("/hello")
    class HelloWorld(api.Resource):
        @secured_ns.accept_roles("role_a")
        def get(self):
            return {"message": "Hello, World!"}

    # When
    api.add_namespace(secured_ns)
    app.register_blueprint(api.blueprint)
    credentials = dict(user_id=user["id"])
    api.security.login(credentials)
    response = client.get("/api/demo/hello")

    # Then
    assert response.status_code == 200
    assert response.json == {"message": "Hello, World!"}


def test_get_error_reponse_if_access_denied(app, api, secured_ns, client, user):
    # Given
    @secured_ns.route("/hello")
    class HelloWorld(api.Resource):
        @secured_ns.accept_roles("role_c")
        def get(self):
            return {"message": "Hello, World!"}

    # When
    api.add_namespace(secured_ns)
    app.register_blueprint(api.blueprint)
    credentials = dict(user_id=user["id"])
    api.security.login(credentials)
    response = client.get("/api/demo/hello")

    # Then
    assert response.status_code == 403
    assert response.json == {"message": "access denied"}
