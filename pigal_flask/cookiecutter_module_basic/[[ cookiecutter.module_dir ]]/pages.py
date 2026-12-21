
from flask import render_template
from app.extensions import ui

bp = ui.Blueprint("[[ cookiecutter.module_dir ]]", __name__)


@bp.route("/")
def index():
    return render_template("[[ cookiecutter.module_dir ]]/index.jinja")

