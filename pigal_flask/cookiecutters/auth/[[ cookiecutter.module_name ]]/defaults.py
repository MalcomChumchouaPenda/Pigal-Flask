from flask import current_app
from app.extensions import api


with current_app.app_context():
    api.security.create_user("demo", "demo")
