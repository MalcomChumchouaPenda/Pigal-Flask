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
def nav(ui):
    # Given
    nav = ui.navigation
    nav.add_menu("main")
    nav.add_link("hello", to="main", label="Hello", endpoint="demo.hello")
    nav.build_menus()
    return nav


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
    bp = ui.Blueprint("demo", __name__)
    return bp


@pytest.fixture
def user():
    return {
        "name": "user_1",
        "roles": ["role_a", "role_b"],
        "permissions": ["do_x", "do_y"],
    }


def test_get_visible_menu_without_restriction(app, bp, nav):
    # Given
    @bp.route("/hello")
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(bp)
    with app.app_context():
        menu = nav.visible_menu("main")

    # Then
    assert len(menu["children"]) == 1
    assert menu["children"][0]["label"] == "Hello"


def test_get_visible_menu_if_authenticated_user(app, bp, rbac, user, nav):
    # Given
    @bp.route("/hello")
    @bp.require_login
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(bp)
    rbac.login(user)
    with app.app_context():
        menu = nav.visible_menu("main")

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
        menu = nav.visible_menu("main")

    # Then
    assert menu["children"] == []


def test_get_visible_menu_if_authorized_user(app, bp, rbac, user, nav):
    # Given
    @bp.route("/hello")
    @bp.accept_roles("role_a")
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(bp)
    rbac.login(user)
    with app.app_context():
        menu = nav.visible_menu("main")

    # Then
    assert len(menu["children"]) == 1
    assert menu["children"][0]["label"] == "Hello"


def test_get_hidden_menu_if_unauthorized_user(app, bp, rbac, user, nav):
    # Given
    @bp.route("/hello")
    @bp.accept_roles("role_c")
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(bp)
    rbac.login(user)
    with app.app_context():
        menu = nav.visible_menu("main")

    # Then
    assert menu["children"] == []
