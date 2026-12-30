from flask import Flask
from .config import Config
from .extensions import api, ui, db


# create Flask app
app = Flask(
    __name__,
    template_folder="theme/templates",
    static_folder="theme/static",
)

app.config.from_object(Config)


# initialize Flask extensions
db.init_app(app)
api.init_app(app)
ui.init_app(app)

# create db
print("\n\tcreate all", db.metadatas)
with app.app_context():
    db.create_all()
    db.create_defaults()
