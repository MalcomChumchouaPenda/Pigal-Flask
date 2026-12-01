from flask import Blueprint, render_template
from app.extensions import rbac


bp = Blueprint('home', __name__)


@bp.route("/")
def index():
    return render_template("home/index.jinja")


@bp.route("/dashboard")
@rbac.login_required
def dashboard():
    return render_template("home/dashboard.jinja")
