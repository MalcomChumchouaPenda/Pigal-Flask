from flask import redirect, url_for, request
from flask_login import current_user
from pigal_flask.mixins import RBACServiceMixin, DBSecurityMixin
from app.extensions import login_manager
from .models import USERS


@login_manager.user_loader
def load_user(user_id):
    for user in USERS.values():
        if user.get_id() == user_id:
            return user
    return None


class RBAC(RBACServiceMixin):

    def get_current_user(self):
        return current_user

    def is_authenticated(self, user):
        return user.is_authenticated

    def has_roles(self, user, *roles):
        for role in roles:
            if role in user.roles:
                return True

    def has_permissions(self, user, *permissions):
        for permission in permissions:
            if permission in user.permissions:
                return True


class DBSecurity(DBSecurityMixin):

    def __init__(self):
        super().__init__()
        self._current = None
        self._passwords = {}
        self.create_db_user("demo", "demo")

    def create_db_user(self, identifier, password):
        self._passwords[identifier] = password

    def login_db_user(self, identifier, password):
        if password == self._passwords.get(identifier):
            self._current = identifier
            return True

    def logout_db_user(self):
        self._current = None

    def get_db_user(self):
        return self._current

    def is_authenticated(self, user):
        return user is not None

    def on_unauthenticated(self):
        return redirect(url_for("db.login", next=request.url))
