# import sys
# import pytest
# from flask import Flask, Blueprint
# from pigal_flask.extensions import ProjectRBAC


# class FakeSecurity:

#     def __init__(self):
#         super().__init__()
#         self._identity = None

#     def login(self, user):
#         self._identity = user

#     def logout(self):
#         self._identity = None

#     def is_authenticated(self):
#         return self._identity is not None

#     def has_roles(self, *roles):
#         if not self.is_authenticated():
#             return False
#         user = self._identity
#         for role in roles:
#             if role in user["roles"]:
#                 return True

#     def on_unauthenticated(self):
#         return "please login"

#     def on_unauthorized(self):
#         return "insufficient privileges"


# @pytest.fixture
# def security():
#     return FakeSecurity()


# @pytest.fixture
# def rbac(security):
#     rbac = ProjectRBAC()
#     rbac.identity_checker(security.is_authenticated)
#     rbac.role_checker(security.has_roles)
#     rbac.unauthenticated_handler(security.on_unauthenticated)
#     rbac.unauthorized_handler(security.on_unauthorized)
#     return rbac


# @pytest.fixture
# def app(tmp_path):
#     return Flask(
#         __name__,
#         instance_path=str(tmp_path),
#         instance_relative_config=True,
#     )


# @pytest.fixture
# def demo_dir(tmp_path, monkeypatch):
#     project_dir = tmp_path / "fake"
#     monkeypatch.syspath_prepend(str(project_dir))
#     demo_dir = project_dir / "modules/demo"
#     contents_dir = demo_dir / "templates/demo"
#     contents_dir.mkdir(parents=True)
#     return demo_dir


# @pytest.fixture
# def demo_name(demo_dir):
#     routes_file = demo_dir / "pages.py"
#     routes_file.touch()
#     import_name = "modules.demo.pages"
#     yield import_name
#     sys.modules.pop(import_name, None)


# @pytest.fixture
# def bp(demo_name):
#     return Blueprint("demo", demo_name)


# @pytest.fixture
# def user():
#     return {
#         "name": "user_1",
#         "roles": ["role_a", "role_b"],
#     }


# def test_accepts_authenticated_when_login_required(app, bp, rbac, security, user):
#     @bp.route("/hello")
#     @bp.require_login
#     def hello():
#         return "Hello World"

#     app.register_blueprint(bp, url_prefix="/demo")
#     security.login(user)
#     client = app.test_client()
#     response = client.get("/demo/hello")

#     assert response.status_code == 200
#     assert response.data == b"Hello World"


# def test_rejects_anonymous_when_login_required(app, bp, rbac):
#     @bp.route("/hello")
#     @bp.require_login
#     def hello():
#         return "Hello World"

#     app.register_blueprint(bp, url_prefix="/demo")
#     client = app.test_client()
#     response = client.get("/demo/hello")

#     assert response.status_code == 200
#     assert response.data == b"please login"


# def test_accepts_authorized_with_roles_accepted(app, bp, rbac, security, user):
#     @bp.route("/hello")
#     @rbac.roles_accepted("role_a")
#     def hello():
#         return "Hello World"

#     app.register_blueprint(bp, url_prefix="/demo")
#     security.login(user)
#     client = app.test_client()
#     response = client.get("/demo/hello")

#     assert response.status_code == 200
#     assert response.data == b"Hello World"


# def test_rejects_unauthorized_with_roles_accepted(app, bp, rbac, security, user):
#     @bp.route("/hello")
#     @rbac.roles_accepted("role_c")
#     def hello():
#         return "Hello World"

#     app.register_blueprint(bp, url_prefix="/demo")
#     security.login(user)
#     client = app.test_client()
#     response = client.get("/demo/hello")

#     assert response.status_code == 200
#     assert response.data == b"insufficient privileges"


# def test_rejects_anonymous_with_roles_accepted(app, bp, rbac):
#     @bp.route("/hello")
#     @rbac.roles_accepted("role_b")
#     def hello():
#         return "Hello World"

#     app.register_blueprint(bp, url_prefix="/demo")
#     client = app.test_client()
#     response = client.get("/demo/hello")

#     assert response.status_code == 200
#     assert response.data == b"please login"
