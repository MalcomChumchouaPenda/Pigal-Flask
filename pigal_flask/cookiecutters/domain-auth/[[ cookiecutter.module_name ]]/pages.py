from flask import render_template, request, redirect, url_for, flash
from app.extensions import ui, api


@ui.unauthenticated_handler
def on_unauthenticated():
    return redirect(url_for("auth.login", next=request.path))


@ui.access_denied_handler
def on_access_denied():
    return render_template("errors/403.hmtl"), 403


bp = ui.Blueprint("auth", __name__)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        credentials = {"name": username, "password": password}
        if not api.authentication.login(credentials):
            flash("invalid username or password", "danger")
            return render_template("auth/login.jinja")
        next_url = request.args.get("next")
        return redirect(next_url or url_for("home.dashboard"))
    return render_template("auth/login.jinja")


@bp.route("/logout")
def logout():
    api.authentication.logout()
    return redirect(url_for("auth.login"))
