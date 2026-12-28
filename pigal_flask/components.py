import os
import json
import base64
import hashlib
import importlib
from pathlib import Path

from blinker import ANY
from flask import Blueprint, current_app, request, flash, url_for, redirect
from flask_admin import Admin, BaseView, expose
from flask_admin.contrib.sqla import ModelView
from flask_restx import Namespace
from sqlalchemy.orm import DeclarativeBase, declared_attr
from cryptography.fernet import Fernet

from .mixins import RBACProtectionMixin, NamingMixin


class APINamespace(RBACProtectionMixin, NamingMixin, Namespace):

    def __init__(self, name, *args, **kwargs):
        kwargs.setdefault("path", "/" + self.to_kebab_case(name))
        super().__init__(name, *args, **kwargs)
        self.init_rbac_protection("api")


class APIService:

    def publish(self, signal, **kwargs):
        return signal.send(self, **kwargs)

    def subscribe(self, signal, receiver, *, sender=ANY, weak=False):
        signal.connect(receiver, sender=sender, weak=weak)
        return receiver

    def unsubscribe(self, signal, receiver, *, sender=ANY):
        return signal.disconnect(receiver, sender=sender)


class UIBlueprint(RBACProtectionMixin, NamingMixin, Blueprint):

    def __init__(self, name, import_name, **kwargs):
        kwargs.setdefault("template_folder", "./templates")
        kwargs.setdefault("url_prefix", self.__generate_prefix(name))
        super().__init__(name, import_name, **kwargs)
        self.init_rbac_protection("ui")

    def __generate_prefix(self, name):
        if name == "home":
            return "/"
        return "/" + self.to_kebab_case(name)


class UINavigation:

    def __init__(self):
        super().__init__()
        self._entries = []
        self.menus = {}

    def add_menu(self, id, label=None, to=None):
        self._entries.append(dict(id=id, label=label, parent=to))

    def add_link(self, id, label=None, to=None, endpoint=None, url=None):
        link = dict(id=id, label=label, parent=to, endpoint=endpoint, url=url)
        self._entries.append(link)

    def build_navigation(self):
        self.add_menu("public_primary_nav")
        self.add_menu("public_secondary_nav")
        self.add_menu("public_utility_nav")
        self.add_menu("public_account_nav")
        self.add_menu("public_legal_nav")
        self.add_menu("public_social_nav")
        self.add_menu("auth_primary_nav")
        self.add_menu("auth_utility_nav")
        self.add_menu("dashboard_primary_nav")
        self.add_menu("dashboard_secondary_nav")
        self.add_menu("dashboard_utility_nav")
        self.add_menu("dashboard_account_nav")

    def build_menus(self):
        self.__create_all_menus()
        self.__build_menu_tree()

    def __create_all_menus(self):
        menus = self.menus
        for entry in self._entries:
            if "url" in entry or "endpoint" in entry:
                continue
            menus[entry["id"]] = {
                "id": entry["id"],
                "label": entry["label"],
                "children": [],
            }

    def __build_menu_tree(self):
        menus = self.menus
        for entry in self._entries:
            child_id = entry["id"]
            parent_id = entry.pop("parent")
            if parent_id is not None:
                if "url" in entry or "endpoint" in entry:
                    child = entry.copy()
                else:
                    child = menus[child_id]
                parent = menus[parent_id]
                parent["children"].append(child)

    @classmethod
    def _find_navigations(cls, app):
        app.logger.debug("looking for navigations...")
        project_dir = os.path.dirname(app.instance_path)
        while "app" in project_dir:
            project_dir = os.path.dirname(project_dir)

        modules_dir = os.path.join(project_dir, "modules")
        if os.path.isdir(modules_dir):
            for module_name in os.listdir(modules_dir):
                if module_name.startswith("_"):
                    continue
                cls.__import_navigation(modules_dir, module_name)

    @classmethod
    def __import_navigation(cls, modules_dir, module_name):
        module_dir = os.path.join(modules_dir, module_name)
        for file_name in ("navigation", "pages"):
            file_path = os.path.join(module_dir, f"{file_name}.py")
            if os.path.isfile(file_path):
                root = f"modules.{module_name}.{file_name}"
                importlib.import_module(root)

    def can_access_url(self, url, user):
        adapter = current_app.url_map.bind("localhost")
        endpoint, _ = adapter.match(url)
        return self.can_access_endpoint(endpoint, user)

    def can_access_endpoint(self, endpoint, user):
        rbac = current_app.extensions["rbac"]
        view = current_app.view_functions.get(endpoint)
        if hasattr(view, "_login_required"):
            return rbac.is_authenticated(user)
        elif hasattr(view, "_accepted_roles"):
            roles = view._accepted_roles
            return rbac.has_roles(user, *roles)
        elif hasattr(view, "_accepted_permissions"):
            permissions = view._accepted_permissions
            return rbac.has_permissions(user, *permissions)
        return True

    def visible_menu(self, root):
        rbac = current_app.extensions["rbac"]
        user = rbac.get_current_user()
        return self.__check_menu(self.menus[root], user)

    def __check_menu(self, menu, user):
        selected = []
        for child in menu["children"]:
            if "children" in child:
                submenu = self.__check_menu(child, user)
                if len(submenu["children"]) > 0:
                    selected.append(submenu)
            elif child["endpoint"] is not None:
                if self.can_access_endpoint(child["endpoint"], user):
                    selected.append(child)
            elif child["url"] is not None:
                if self.can_access_url(child["url"], user):
                    selected.append(child)
        return {"id": menu["id"], "label": menu["label"], "children": selected}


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


class DBSecurity:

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
