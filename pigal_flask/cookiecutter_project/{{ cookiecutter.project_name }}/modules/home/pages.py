from flask import render_template
from flask_login import login_required
from pigal_flask import UI

ui = UI(__name__)


@ui.route("/")
def index():
    return render_template("home/index.jinja")


@ui.route("/dashboard")
@login_required
def dashboard():
    return render_template("home/dashboard.jinja")
