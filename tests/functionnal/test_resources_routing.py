import pytest
from flask import Flask
from pigal_flask.extensions import ProjectAPI


@pytest.fixture
def app():
    # Given
    return Flask(__name__)


@pytest.fixture
def client(app):
    # Given
    return app.test_client()


@pytest.fixture
def api():
    # Given
    return ProjectAPI()


@pytest.fixture
def ns(api):
    # Given
    return api.Namespace("demo")


def test_get_basic_response(app, api, ns, client):
    # Given
    @ns.route("/hello")
    class HelloWorld(api.Resource):
        def get(self):
            return {'message': 'Hello, World!'}

    # When
    api.add_namespace(ns)
    app.register_blueprint(api.blueprint)
    response = client.get("/api/demo/hello")

    # Then
    assert response.status_code == 200
    assert response.json == {"message": "Hello, World!"}


