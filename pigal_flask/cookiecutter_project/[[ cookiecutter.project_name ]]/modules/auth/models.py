from flask_login import UserMixin


class User(UserMixin):

    def __init__(self, id, username):
        self.id = id
        self.username = username


USERS = {"admin": User(1, "admin")}
