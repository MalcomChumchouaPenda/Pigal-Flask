from pigal_flask.mixins import AppSecurityMixin


class AppSecurity(AppSecurityMixin):

    delete_user = lambda: True
    edit_user = lambda: True
    change_password = lambda: True
    create_role = lambda: True
    delete_role = lambda: True
    get_role = lambda: True
    edit_role = lambda: True
    revoke_role = lambda: True
    revoke_permission = lambda: True

    def __init__(self):
        super().__init__()
        self._identity = None
        self._store = {}

    def create_user(self, user_id, password, **kwargs):
        user = dict(id=user_id, pwd=password, roles=[], permissions=[])
        self._store[user_id] = user

    def get_user(self, user_id):
        return self._store[user_id]

    def assign_role(self, user, role_name):
        user["roles"].append(role_name)
        return user

    def assign_permission(self, user, permission):
        user["permissions"].append(permission)
        return user

    def login(self, credentials):
        # user = self._store[credentials["user_id"]]
        self._identity = credentials["user_id"]
        return True

    def logout(self):
        self._identity = None
        return False

    def get_current_user(self):
        return self._identity

    def is_authenticated(self, user):
        return user is not None

    def has_role(self, user, role):
        return role in user["roles"]

    def has_permission(self, user, permission):
        return permission in user["permissions"]
