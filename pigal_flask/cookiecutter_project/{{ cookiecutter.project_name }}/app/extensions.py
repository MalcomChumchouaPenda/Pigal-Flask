from flask_login import LoginManager
from pigal_flask import ProjectManager, ProjectDB, ProjectRBAC


db = ProjectDB()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
project_manager = ProjectManager()
rbac = ProjectRBAC()
