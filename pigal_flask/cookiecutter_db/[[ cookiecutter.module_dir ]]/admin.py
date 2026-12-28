from flask import redirect, url_for, request, current_app, flash
from flask_admin import BaseView, expose
from app.extensions import db
from .models import Item


class DBLoginView(BaseView):

    def __init__(self, **kwargs):
        kwargs["name"] = "Database Login"
        kwargs["endpoint"] = "dbloginview"
        kwargs["url"] = "/admin/login"
        super().__init__(**kwargs)

    @expose("/", methods=("GET", "POST"))
    def index(self):
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            db = current_app.extensions["db"]
            if not db.security.login_db_user(username, password):
                flash("Invalid username or password.", "danger")
                return self.render("admin/login.html")
            return redirect(url_for("admin.index"))
        return self.render("admin/login.html")


db.add_view(DBLoginView())
db.add_view(db.ModelView(Item, db.session))
