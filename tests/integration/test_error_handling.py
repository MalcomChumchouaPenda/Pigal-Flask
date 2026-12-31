import pytest
from flask import Flask
from pigal_flask.extensions import ProjectUI


@pytest.fixture
def ui():
    # Given
    return ProjectUI()


@pytest.fixture
def app(ui):
    # Given
    app = Flask(__name__)
    app.extensions["ui"] = ui
    return app


@pytest.fixture
def client(app):
    # Given
    return app.test_client()


@pytest.fixture
def bp(app, ui):
    # Given
    @ui.http_exception_handler
    def on_http_error(error):
        return "HTTP error", error.code

    @ui.exception_handler
    def on_internal_error(error):
        return "Internal error", 500

    bp = ui.Blueprint("demo", __name__)
    ui.register_http_error_handlers(app)
    return bp


def test_get_http_error(app, bp, client):
    # Given
    @bp.route("/hello")
    def hello():
        return "Hello World"

    # When
    app.register_blueprint(bp)
    response = client.get("/demo/bye")

    # Then
    print(response.data)
    assert response.status_code == 404
    assert response.data == b"HTTP error"


def test_get_internal_error(app, bp, client):
    # Given
    @bp.route("/hello")
    def hello():
        raise RuntimeError

    # When
    app.register_blueprint(bp)
    response = client.get("/demo/hello")

    # Then
    assert response.status_code == 500
    assert response.data == b"Internal error"
