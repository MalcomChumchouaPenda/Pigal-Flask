from flask import Flask
from .config import Config
from .extensions import api, ui, db


def create_app(config=Config):
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )

    app.config.from_object(config)
    _init_extensions(app)
    _create_data(app)
    return app


def _init_extensions(app):
    db.init_app(app)
    api.init_app(app)
    ui.init_app(app)
    return app


def _create_data(app):
    with app.app_context():
        db.create_all()
        db.create_defaults()
    return app
