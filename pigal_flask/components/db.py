import json
from pathlib import Path
from flask import current_app, request, flash, url_for, redirect
from flask_admin import Admin, BaseView, expose
from flask_admin.contrib.sqla import ModelView
from sqlalchemy.orm import DeclarativeBase, declared_attr
from ..mixins import AuthenticationServiceMixin, ProjectLoaderMixin, NameProviderMixin


class DBAdmin(Admin):

    def init_app(self, app, *args, **kwargs):
        super().init_app(app, *args, **kwargs)
        project_name = app.config["PIGAL_PROJECT_NAME"]
        self.name = f"{project_name} Admin"


class DBModel(NameProviderMixin, DeclarativeBase):

    @classmethod
    def _find_domain_name(cls, import_name):
        if "models" in import_name:
            name_parts = import_name.split(".")
            i = name_parts.index("models")
            return name_parts[i - 1]

    @declared_attr
    def __bind_key__(cls):
        return cls._find_domain_name(cls.__module__)

    @declared_attr
    def __tablename__(cls):
        model_name = cls.to_snake_case(cls.__name__)
        domain_name = cls._find_domain_name(cls.__module__)
        if domain_name is None:
            return model_name
        return f"{domain_name}_{model_name}"


class DBModelView(ModelView):

    def __init__(self, model, *args, **kwargs):
        kwargs.setdefault("category", model.__bind_key__)
        super().__init__(model, *args, **kwargs)

    def is_accessible(self):
        db = current_app.extensions["db"]
        user = db.authentication.get_current_user()
        return db.authentication.is_authenticated(user)

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for("db_authentication_view.login", next=request.url))


class DBAuthenticationView(BaseView):

    def __init__(self, **kwargs):
        kwargs["name"] = ".."
        kwargs["endpoint"] = "db_authentication_view"
        kwargs["url"] = "/admin/auth"
        super().__init__(**kwargs)

    @expose("/")
    def index(self):
        db = current_app.extensions["db"]
        if db.authentication.has_authenticated_user():
            return redirect(url_for("admin.index"))
        return redirect(url_for("db_authentication_view.login"))

    @expose("/login", methods=("GET", "POST"))
    def login(self):
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            credentials = {"user_id": username, "password": password}
            db = current_app.extensions["db"]
            if not db.authentication.login(credentials):
                flash("Invalid username or password.", "danger")
                return self.render("admin/login.html")
            return redirect(url_for("admin.index"))
        return self.render("admin/login.html")

    @expose("/logout")
    def logout(self):
        db = current_app.extensions["db"]
        db.authentication.logout()
        return redirect(url_for("admin.index"))


class DBAuthentication(AuthenticationServiceMixin, ProjectLoaderMixin):

    def __init__(self):
        super().__init__()
        self._current_user = None
        self.project_dir = None
        self.store_path = None

    def init_app(self, app):
        self.init_project_dir(app)
        options = app.config["PIGAL_DB_AUTHENTICATION_OPTIONS"]
        if options["path"].startswith("/"):
            self.store_path = Path(self.project_dir) / options["path"][1:]
        else:
            self.store_path = Path(options["path"])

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

    def create_default_user(self, user_id, password):
        store = self.load_store()
        store[user_id] = password
        self.save_store(store)

    def change_password(self, user_id, password):
        store = self.load_store()
        store[user_id] = password
        self.save_store(store)

    def edit_user(self, user_id, **kwargs):
        pass

    def get_user(self, user_id):
        store = self.load_store()
        if user_id in store:
            return user_id
        return None

    def delete_user(self, user_id):
        store = self.load_store()
        store.pop(user_id)
        self.save_store(store)

    def login(self, credentials):
        store = self.load_store()
        user_id = credentials.get("user_id")
        password = credentials.get("password")
        if password == store.get(user_id):
            self._current_user = user_id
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
