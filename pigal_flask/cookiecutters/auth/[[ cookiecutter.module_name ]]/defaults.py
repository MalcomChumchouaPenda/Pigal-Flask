from flask import current_app
from app.extensions import api, db


with current_app.app_context():
    db.authentication.create_default_user("root", "admin")
    api.security.create_default_user("demo", "demo")
