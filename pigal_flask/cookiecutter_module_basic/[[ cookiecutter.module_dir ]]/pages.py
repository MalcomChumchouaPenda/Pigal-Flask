from flask import Blueprint, render_template


bp = Blueprint("[[ cookiecutter.module_dir ]]", __name__)


@bp.route("/")
def index():
    return render_template("[[ cookiecutter.module_dir ]]/index.jinja")

