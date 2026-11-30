from flask import render_template, request, redirect, url_for
from flask_login import login_user, logout_user
from pigal_flask import UI
from .models import USERS

ui = UI(__name__)


@ui.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        username = request.form["username"]

        user = USERS.get(username)
        if user:
            login_user(user)
            return redirect(url_for("home.dashboard"))

    return render_template("auth/login.jinja")


@ui.route("/logout")
def logout():

    logout_user()
    return redirect(url_for("auth.login"))
