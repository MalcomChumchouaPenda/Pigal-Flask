from flask_login import LoginManager
from pigal_flask.extensions import (
    ProjectUI,
    ProjectAPI,
    ProjectDB,
    ProjectRBAC,
)


login_manager = LoginManager()
login_manager.login_view = "auth.login"


db = ProjectDB()
ui = ProjectUI()
api = ProjectAPI()
