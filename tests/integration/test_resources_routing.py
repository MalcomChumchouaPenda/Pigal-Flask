import pytest
from flask import Flask
from pigal_flask.extensions import ProjectAPI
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
def api():
    # Given
    return ProjectAPI()


@pytest.fixture
def app(api, rbac):
    # Given
    app = Flask(__name__)
    app.extensions["rbac"] = rbac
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
def user():
    return {
        "name": "user_1",
        "roles": ["role_a", "role_b"],
        "permissions": ["do_x", "do_y"],
    }


def test_get_success_if_authenticated_user(app, api, secured_ns, rbac, client, user):
    # Given
    @secured_ns.route("/hello")
    class HelloWorld(api.Resource):
        @secured_ns.require_login
        def get(self):
            return {"message": "Hello, World!"}

    # When
    api.add_namespace(secured_ns)
    app.register_blueprint(api.blueprint)
    rbac.login(user)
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


def test_get_success_response_if_access(app, api, secured_ns, rbac, client, user):
    # Given
    @secured_ns.route("/hello")
    class HelloWorld(api.Resource):
        @secured_ns.accept_roles("role_a")
        def get(self):
            return {"message": "Hello, World!"}

    # When
    api.add_namespace(secured_ns)
    app.register_blueprint(api.blueprint)
    rbac.login(user)
    response = client.get("/api/demo/hello")

    # Then
    assert response.status_code == 200
    assert response.json == {"message": "Hello, World!"}


def test_get_error_reponse_if_access_denied(app, api, secured_ns, rbac, client, user):
    # Given
    @secured_ns.route("/hello")
    class HelloWorld(api.Resource):
        @secured_ns.accept_roles("role_c")
        def get(self):
            return {"message": "Hello, World!"}

    # When
    api.add_namespace(secured_ns)
    app.register_blueprint(api.blueprint)
    rbac.login(user)
    response = client.get("/api/demo/hello")

    # Then
    assert response.status_code == 403
    assert response.json == {"message": "access denied"}
