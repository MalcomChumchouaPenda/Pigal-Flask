from flask_login import LoginManager, UserMixin

login_manager = LoginManager()
login_manager.login_view = "auth.login"


class User(UserMixin):

    def __init__(self, id, username):
        self.id = id
        self.username = username

USERS = {
    "admin": User(1, "admin")
}


@login_manager.user_loader
def load_user(user_id):
    for user in USERS.values():
        if user.get_id() == user_id:
            return user
    return None
