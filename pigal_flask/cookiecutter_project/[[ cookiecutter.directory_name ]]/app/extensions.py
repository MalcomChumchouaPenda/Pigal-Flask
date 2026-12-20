from flask_login import LoginManager
from pigal_flask import ProjectUI, ProjectAPI, ProjectDB, ProjectRBAC, ProjectNavigation


login_manager = LoginManager()
login_manager.login_view = "auth.login"

db = ProjectDB()
ui = ProjectUI()
api = ProjectAPI()
nav = ProjectNavigation()
rbac = ProjectRBAC()
