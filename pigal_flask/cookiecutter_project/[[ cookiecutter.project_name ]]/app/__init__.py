from flask import Flask
from modules.auth.services import *
from .extensions import project_manager, login_manager, rbac, nav
from .config import Config


# create Flask app
app = Flask(
    __name__,
    template_folder="theme/templates",
    static_folder="theme/static",
)

app.config.from_object(Config)

# initialize Flask extensions
login_manager.init_app(app)
project_manager.init_app(app)
rbac.init_app(app)
nav.init_app(app)
