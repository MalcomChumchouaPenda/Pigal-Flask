from flask import session
from werkzeug.security import check_password_hash, generate_password_hash
from pigal_flask.mixins import AppSecurityMixin
from app.extensions import db
from .models import User, Role, Permission


class AppSecurity(AppSecurityMixin):

    SESSION_KEY = "user_id"

    # Default user / roles / permissions

    def create_default_user(self, user_id, password, **kwargs):
        user = db.session.get(User, user_id)
        if user is None:
            user = User(name=user_id)
            user.password = generate_password_hash(password)
            db.session.add(user)
            db.session.commit()
        return user

    def create_default_role(self, role_id, **kwargs):
        role = db.session.get(Role, role_id)
        if role is None:
            role = Role(name=role_id)
            db.session.add(role)
            db.session.commit()
        return role

    def create_default_permission(self, permission_id, **kwargs):
        permission = db.session.get(Permission, permission_id)
        if permission is None:
            permission = Permission(name=permission_id)
            db.session.add(permission)
            db.session.commit()
        return permission

    def assign_role(self, user_id, role_id):
        user = db.session.get(User, user_id)
        if user is None:
            raise LookupError(f"User '{user_id}' not found.")

        role = db.session.get(Role, role_id)
        if role is None:
            raise LookupError(f"Role '{role_id}' not found.")

        if role not in user.roles:
            user.roles.append(role)
            db.session.commit()
        return True

    def assign_permission(self, user_id, permission_id):
        user = db.session.get(User, user_id)
        if user is None:
            raise LookupError(f"User '{user_id}' not found.")

        permission = db.session.get(Role, permission_id)
        if permission is None:
            raise LookupError(f"Role '{permission_id}' not found.")

        if permission not in user.permissions:
            user.permissions.append(permission)
            db.session.commit()
        return True

    #
    #  Authentication
    #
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

    #
    # Authorization
    #

    def has_role(self, user, role_id):
        return any(role.name == role_id for role in user.roles)

    def has_permission(self, user, permission_id):
        return any(permission.name == permission_id for permission in user.permissions)
