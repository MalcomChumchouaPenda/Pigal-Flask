from flask_login import current_user
from app.extensions import login_manager, rbac
from .models import USERS


@login_manager.user_loader
def load_user(user_id):
    for user in USERS.values():
        if user.get_id() == user_id:
            return user
    return None


@rbac.identity_checker
def is_authenticated():
    return current_user.is_authenticated


@rbac.role_checker
def is_authorized(*roles):
    for role in roles:
        if role in current_user.roles:
            return True
        