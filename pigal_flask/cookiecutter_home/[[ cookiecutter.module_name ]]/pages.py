from flask import render_template
from app.extensions import ui


bp = ui.Blueprint("home", __name__)


@bp.route("/")
def index():
    return render_template("home/index.jinja")


@bp.route("/dashboard")
@bp.require_login
def dashboard():
    return render_template("home/dashboard.jinja")
