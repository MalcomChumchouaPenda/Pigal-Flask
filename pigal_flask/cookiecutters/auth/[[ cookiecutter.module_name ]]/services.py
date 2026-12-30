from flask import session
from werkzeug.security import check_password_hash
from pigal_flask.mixins import AppSecurityMixin
from app.extensions import db
from .models import User


class AppSecurity(AppSecurityMixin):

    SESSION_KEY = "user_id"

    def login(self, credentials):
        user = db.session.get(User, credentials["name"])
        if user is None:
            return False

        if not check_password_hash(user.password, credentials["password"]):
            return False

        session.pop(self.SESSION_KEY, None)
        session[self.SESSION_KEY] = user.name
        return True

    def logout(self):
        if self.SESSION_KEY not in session:
            return False

        session.pop(self.SESSION_KEY)
        return True

    def get_current_user(self):
        user_id = session.get(self.SESSION_KEY)

        if user_id is None:
            return None

        return db.session.get(User, user_id)

    def is_authenticated(self, user):
        if user is None:
            return False
        return session.get(self.SESSION_KEY) == user.name

    def has_role(self, user, role):
        return role in user["roles"]

    def has_permission(self, user, permission):
        return permission in user["permissions"]
