from flask_login import LoginManager
from pigal_flask.components.app import AppRegistry
from pigal_flask.extensions import (
    ProjectUI,
    ProjectAPI,
    ProjectDB,
    ProjectRBAC,
)


login_manager = LoginManager()
login_manager.login_view = "auth.login"

registry = AppRegistry(__file__)
db = ProjectDB(registry)
rbac = ProjectRBAC(registry)
ui = ProjectUI(registry=registry)
api = ProjectAPI(registry=registry)
