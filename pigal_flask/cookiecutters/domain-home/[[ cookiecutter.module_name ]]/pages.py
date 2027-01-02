from flask import render_template
from app.extensions import ui


@ui.http_exception_handler
def on_http_error(error):
    return (
        render_template(
            "home/error.html",
            code=error.code,
            name=error.name,
            message=error.description,
        ),
        error.code,
    )


@ui.exception_handler
def on_internal_error(error):
    return (
        render_template(
            "home/error.html",
            code=500,
            name="Internal Server Error",
            message="Une erreur inattendue est survenue.",
        ),
        500,
    )


bp = ui.Blueprint("home", __name__)


@bp.route("/")
def index():
    return render_template("home/index.jinja")


@bp.route("/dashboard")
@bp.require_login
def dashboard():
    return render_template("home/dashboard.jinja")
