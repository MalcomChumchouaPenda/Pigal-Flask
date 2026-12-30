from flask import current_app
from app.extensions import api, db


with current_app.app_context():
    db.security.create_user("root", "admin")
    api.security.create_user("demo", "demo")
