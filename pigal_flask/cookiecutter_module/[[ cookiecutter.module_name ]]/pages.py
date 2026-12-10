from flask import Blueprint, render_template


bp = Blueprint("[[ cookiecutter.module_name ]]", __name__)


@bp.route("/")
def index():
    return render_template("[[ cookiecutter.module_name ]]/index.jinja")


@bp.route("/dashboard")
def dashboard():
    return render_template("[[ cookiecutter.module_name ]]/dashboard.jinja")
