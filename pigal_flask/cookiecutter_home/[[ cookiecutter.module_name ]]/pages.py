from flask import render_template, current_app
from app.extensions import ui


bp = ui.Blueprint("home", __name__)


@bp.route("/")
def index():
    for rule in current_app.url_map.iter_rules():
        view_func = current_app.view_functions[rule.endpoint]
        print(rule.rule, "->", view_func.__name__, "++", rule.endpoint)
    return render_template("home/index.jinja")


@bp.route("/dashboard")
@bp.require_login
def dashboard():
    return render_template("home/dashboard.jinja")
