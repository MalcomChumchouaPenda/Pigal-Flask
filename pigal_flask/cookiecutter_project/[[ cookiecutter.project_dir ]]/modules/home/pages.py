from flask import render_template
from app.extensions import ui, rbac


bp = ui.Blueprint("home", __name__)


@bp.route("/")
def index():
    return render_template("home/index.jinja")


@bp.route("/dashboard")
@rbac.login_required
def dashboard():
    return render_template("home/dashboard.jinja")
