from flask import Blueprint, render_template
from app.extensions import rbac, nav


bp = Blueprint("home", __name__)

nav.add_menu("navbar")
nav.add_link("home", label="Accueil", to="navbar", url="/")
nav.add_link("dashboard", label="Dashboard", to="navbar", url="/dashboard")


@bp.route("/")
def index():
    return render_template("home/index.jinja")


@bp.route("/dashboard")
@rbac.login_required
def dashboard():
    return render_template("home/dashboard.jinja")
