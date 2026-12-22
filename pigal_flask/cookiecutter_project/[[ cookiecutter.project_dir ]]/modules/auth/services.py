from flask import redirect, url_for, request
from flask_login import current_user
from pigal_flask.interfaces import RBACMixin
from app.extensions import login_manager
from .models import USERS


@login_manager.user_loader
def load_user(user_id):
    for user in USERS.values():
        if user.get_id() == user_id:
            return user
    return None


class RBAC(RBACMixin):

    def get_current_user(self):
        return current_user

    def is_authenticated(self, user):
        return user.is_authenticated

    def has_roles(self, user, *roles):
        for role in roles:
            if role in user.roles:
                return True

    def on_api_unauthenticated_user(self):
        pass

    def on_api_unauthorized_user(self):
        pass

    def on_ui_unauthenticated_user(self):
        return redirect(url_for("auth.login", next=request.path))

    def on_ui_unauthorized_user(self):
        return "Hey"
        
