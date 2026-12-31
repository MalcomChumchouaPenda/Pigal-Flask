import pytest
from flask import Flask
from pigal_flask.extensions import ProjectUI, ProjectAPI
from pigal_flask.mixins import AuthenticationServiceMixin, AuthorizationServiceMixin


class FakeAuthentication(AuthenticationServiceMixin):

    def __init__(self):
        super().__init__()
        self._identity = None
        self._store = {}

    def create_default_user(self, user_id, password, **kwargs):
        user = dict(id=user_id, pwd=password, roles=[], permissions=[])
        self._store[user_id] = user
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


class FakeAuthorization(AuthorizationServiceMixin):

    def create_default_role(self, role_id, **kwargs):
        return super().create_default_role(role_id, **kwargs)

    def create_default_permission(self, permission_id, **kwargs):
        return super().create_default_permission(permission_id, **kwargs)

    def assign_default_role(self, user, role):
        user["roles"].append(role)
        return user

    def assign_default_permission(self, user, permission):
        user["permissions"].append(permission)
        return user

    def has_role(self, user, role):
        return role in user["roles"]

    def has_permission(self, user, permission):
        return permission in user["permissions"]


@pytest.fixture
def api():
    # Given
    api = ProjectAPI()
    api.authentication = FakeAuthentication()
    api.authorization = FakeAuthorization()
    return api


@pytest.fixture
def ui():
    # Given
    return ProjectUI()


@pytest.fixture
def nav(ui):
    # Given
    nav = ui.navigation
    nav.add_nav("main")
    nav.add_link("hello", "main", label="Hello", endpoint="demo.hello")
    nav.build_menus()
    return nav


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


@pytest.fixture
def user(api):
    # Given
    user = api.authentication.create_default_user("user_1", "0000")
    user = api.authorization.assign_default_role(user, "role_a")
    user = api.authorization.assign_default_role(user, "role_b")
    user = api.authorization.assign_default_permission(user, "do_x")
    user = api.authorization.assign_default_permission(user, "do_y")
    return user


def test_get_visible_menus_without_restriction(app, bp, nav):
    # Given
    @bp.route("/hello")
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(bp)
    with app.app_context():
        menu = nav.visible_menus("main")

    # Then
    assert len(menu["children"]) == 1
    assert menu["children"][0]["label"] == "Hello"


def test_get_visible_menus_if_authenticated_user(app, bp, api, user, nav):
    # Given
    @bp.route("/hello")
    @bp.require_login
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(bp)
    credentials = dict(user_id=user["id"])
    api.authentication.login(credentials)
    with app.app_context():
        menu = nav.visible_menus("main")

    # Then
    assert len(menu["children"]) == 1
    assert menu["children"][0]["label"] == "Hello"


def test_get_hidden_menu_if_unauthenticated_user(app, bp, nav):
    # Given
    @bp.route("/hello")
    @bp.require_login
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(bp)
    with app.app_context():
        menu = nav.visible_menus("main")

    # Then
    assert menu["children"] == []


def test_get_visible_menus_if_authorized_user(app, bp, api, user, nav):
    # Given
    @bp.route("/hello")
    @bp.accept_roles("role_a")
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(bp)
    credentials = dict(user_id=user["id"])
    api.authentication.login(credentials)
    with app.app_context():
        menu = nav.visible_menus("main")

    # Then
    assert len(menu["children"]) == 1
    assert menu["children"][0]["label"] == "Hello"


def test_get_hidden_menu_if_unauthorized_user(app, bp, api, user, nav):
    # Given
    @bp.route("/hello")
    @bp.accept_roles("role_c")
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(bp)
    credentials = dict(user_id=user["id"])
    api.authentication.login(credentials)
    with app.app_context():
        menu = nav.visible_menus("main")

    # Then
    assert menu["children"] == []
