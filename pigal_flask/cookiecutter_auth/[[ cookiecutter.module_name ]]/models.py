from flask_login import UserMixin


class User(UserMixin):

    def __init__(self, id, username, *roles):
        self.id = id
        self.username = username
        self.roles = list(roles)
        self.permissions = []


USERS = {"admin": User(1, "admin", "admin")}
