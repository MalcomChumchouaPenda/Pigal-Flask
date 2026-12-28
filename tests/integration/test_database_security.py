# import pytest

# from unittest.mock import Mock
# from flask import Flask
# from flask_admin import Admin

# from myframework.admin.views import DBLoginView


# @pytest.fixture
# def auth_service():
#     return Mock()


# @pytest.fixture
# def app(auth_service):
#     app = Flask(__name__)
#     app.config["SECRET_KEY"] = "test-secret"

#     admin = Admin(app, url="/admin")

#     admin.add_view(
#         DBLoginView(
#             auth_service=auth_service,
#             name="Login",
#             endpoint="login",
#         )
#     )

#     return app


# @pytest.fixture
# def client(app):
#     return app.test_client()


# class TestDBLoginView:

#     def test_login_page_is_accessible(self, client):
#         # When
#         response = client.get("/admin/login")

#         # Then
#         assert response.status_code == 200

#     def test_login_page_displays_login_form(self, client):
#         # When
#         response = client.get("/admin/login")

#         # Then
#         html = response.get_data(as_text=True)

#         assert 'name="username"' in html
#         assert 'name="password"' in html
#         assert 'type="password"' in html

#     def test_login_with_valid_credentials(self, client, auth_service):
#         # Given
#         auth_service.authenticate.return_value = Mock(is_authenticated=True)

#         # When
#         response = client.post(
#             "/admin/login",
#             data={
#                 "username": "admin",
#                 "password": "secret",
#             },
#         )

#         # Then
#         auth_service.authenticate.assert_called_once_with(
#             "admin",
#             "secret",
#         )

#         assert response.status_code == 302
#         assert response.headers["Location"].endswith("/admin/")

#     def test_login_with_invalid_credentials(self, client, auth_service):
#         # Given
#         auth_service.authenticate.return_value = None

#         # When
#         response = client.post(
#             "/admin/login",
#             data={
#                 "username": "admin",
#                 "password": "wrong-password",
#             },
#         )

#         # Then
#         assert response.status_code == 200

#         html = response.get_data(as_text=True)
#         assert "Invalid username or password" in html

#     def test_login_calls_authentication_service(self, client, auth_service):
#         # Given
#         auth_service.authenticate.return_value = None

#         # When
#         client.post(
#             "/admin/login",
#             data={
#                 "username": "admin",
#                 "password": "secret",
#             },
#         )

#         # Then
#         auth_service.authenticate.assert_called_once()
