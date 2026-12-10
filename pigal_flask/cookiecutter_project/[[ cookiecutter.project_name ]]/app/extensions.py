from flask_login import LoginManager
from pigal_flask import ProjectManager, ProjectDB, ProjectRBAC, ProjectNavigation


login_manager = LoginManager()
login_manager.login_view = "auth.login"

db = ProjectDB()
project_manager = ProjectManager()
nav = ProjectNavigation()
rbac = ProjectRBAC()
