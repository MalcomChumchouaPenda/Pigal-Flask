from flask import Blueprint, render_template


bp = Blueprint("[[ cookiecutter.directory_name ]]", __name__)


@bp.route("/")
def index():
    return render_template("[[ cookiecutter.directory_name ]]/index.jinja")


@bp.route("/dashboard")
def dashboard():
    return render_template("[[ cookiecutter.directory_name ]]/dashboard.jinja")
