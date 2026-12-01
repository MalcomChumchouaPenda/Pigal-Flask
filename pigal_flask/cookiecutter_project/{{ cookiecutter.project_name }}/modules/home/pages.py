from flask import Blueprint, render_template
from flask_login import login_required


bp = Blueprint('home', __name__)


@bp.route("/")
def index():
    return render_template("home/index.jinja")


@bp.route("/dashboard")
@login_required
def dashboard():
    return render_template("home/dashboard.jinja")
