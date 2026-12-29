import json
import base64
import hashlib
from pathlib import Path
from flask import current_app, request, flash, url_for, redirect
from flask_admin import Admin, BaseView, expose
from flask_admin.contrib.sqla import ModelView
from sqlalchemy.orm import DeclarativeBase, declared_attr
from cryptography.fernet import Fernet
from ..mixins import UserServiceMixin, AuthenticationServiceMixin


class DBAdmin(Admin):

    def init_app(self, app, *args, **kwargs):
        super().init_app(app, *args, **kwargs)
        project_name = app.config["PIGAL_PROJECT_NAME"]
        self.name = f"{project_name} Admin"


class DBModel(DeclarativeBase):

    @classmethod
    def _find_key(cls, import_name, near):
        name_parts = import_name.split(".")
        i = name_parts.index(near)
        return name_parts[i - 1]

    @declared_attr
    def __bind_key__(cls):
        try:
            return cls._find_key(cls.__module__, "models")
        except ValueError:
            return None

    @declared_attr
    def __tablename__(cls):
        try:
            key = cls._find_key(cls.__module__, "models")
            name = cls.__name__.lower()
            return f"{key}_{name}"
        except ValueError:
            return cls.__name__.lower()


class DBModelView(ModelView):

    def __init__(self, model, *args, **kwargs):
        kwargs.setdefault("category", model.__bind_key__)
        super().__init__(model, *args, **kwargs)

    def is_accessible(self):
        db = current_app.extensions["db"]
        user = db.security.get_current_user()
        return db.security.is_authenticated(user)

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for("db_security_view.login", next=request.url))


class DBSecurityView(BaseView):

    def __init__(self, **kwargs):
        kwargs["name"] = ".."
        kwargs["endpoint"] = "db_security_view"
        kwargs["url"] = "/admin/auth"
        super().__init__(**kwargs)

    @expose("/")
    def index(self):
        db = current_app.extensions["db"]
        if db.security.has_authenticated_user():
            return redirect(url_for("admin.index"))
        return redirect(url_for("db_security_view.login"))

    @expose("/login", methods=("GET", "POST"))
    def login(self):
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            db = current_app.extensions["db"]
            if not db.security.login(username, password):
                flash("Invalid username or password.", "danger")
                return self.render("admin/login.html")
            return redirect(url_for("admin.index"))
        return self.render("admin/login.html")

    @expose("/logout")
    def logout(self):
        db = current_app.extensions["db"]
        db.security.logout()
        return redirect(url_for("admin.index"))


class DBSecurity(UserServiceMixin, AuthenticationServiceMixin):

    def __init__(self, registry):
        super().__init__()
        root_dir = Path(registry.project_dir)
        self.store_path = root_dir / "databases" / ".dbstore"
        self._current_user = None

    def load_store(self):
        path = self.store_path
        if not path.exists():
            return {}
        text = path.read_text()
        if len(text.strip()) == 0:
            return {}
        return json.loads(text)

    def save_store(self, data):
        self.store_path.write_text(json.dumps(data))

    def create_user(self, userid, password):
        store = self.load_store()
        store[userid] = password
        self.save_store(store)

    def change_password(self, userid, password):
        store = self.load_store()
        store[userid] = password
        self.save_store(store)

    def edit_user(self, userid, **kwargs):
        pass

    def get_user(self, userid):
        store = self.load_store()
        if userid in store:
            return userid
        return None

    def delete_user(self, userid):
        store = self.load_store()
        store.pop(userid)
        self.save_store(store)

    def login(self, credentials):
        store = self.load_store()
        userid = credentials.get("userid")
        password = credentials.get("password")
        if password == store.get(userid):
            self._current_user = userid
            return True
        return False

    def logout(self):
        self._current_user = None

    def get_current_user(self):
        return self._current_user

    def is_authenticated(self, user):
        if user is None:
            return False
        return self._current_user == user

    def has_authenticated_user(self):
        return self._current_user is not None
