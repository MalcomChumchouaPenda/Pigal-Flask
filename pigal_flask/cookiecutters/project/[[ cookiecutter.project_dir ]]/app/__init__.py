from flask import Flask
from domains.auth.services import *
from .config import Config
from .extensions import api, ui, db, rbac, login_manager


# create Flask app
app = Flask(
    __name__,
    template_folder="theme/templates",
    static_folder="theme/static",
)

app.config.from_object(Config)


# initialize Flask extensions
login_manager.init_app(app)

# initialize Flask extensions
rbac.init_app(app)
api.init_app(app)
db.init_app(app)
ui.init_app(app)

# create db
with app.app_context():
    db.create_all()
