import json
import base64
import hashlib
from pathlib import Path
from flask import current_app, request, flash, url_for, redirect
from flask_admin import Admin, BaseView, expose
from flask_admin.contrib.sqla import ModelView
from sqlalchemy.orm import DeclarativeBase, declared_attr
from cryptography.fernet import Fernet
from ..mixins import DBSecurityMixin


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
        db = current_app.extensions["db"]
        return db.security.on_unauthenticated()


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


class DBSecurity(DBSecurityMixin):

    def __init__(self):
        super().__init__()
        self._path = None
        self._fernet = None
        self._current_user = None

    @classmethod
    def generate_fernet_key(cls, value):
        digest = hashlib.sha256(value.encode("utf-8")).digest()
        return base64.urlsafe_b64encode(digest)

    def init_store(self, path, key):
        key = self.generate_fernet_key(key)
        self._path = Path(path)
        self._fernet = Fernet(key)

    def load_store(self):
        if not self._path.exists():
            return {}
        encrypted = self._path.read_bytes()
        decrypted = self._fernet.decrypt(encrypted)
        return json.loads(decrypted)

    def save_store(self, data):
        encoded = json.dumps(data).encode()
        encrypted = self._fernet.encrypt(encoded)
        self._path.write_bytes(encrypted)

    def create_user(self, identifier, password):
        store = self.load_store()
        store[identifier] = password
        self.save_store(store)

    def login(self, identifier, password):
        store = self.load_store()
        if password == store.get(identifier):
            self._current_user = identifier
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

    def on_unauthenticated(self):
        return redirect(url_for("db_security_view.index", next=request.url))
