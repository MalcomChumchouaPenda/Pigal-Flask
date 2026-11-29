from flask import Flask

from modules.home import bp as home_bp
from modules.auth import bp as auth_bp
from modules.auth import services
from .extensions import login_manager


def create_app(config=None):

    app = Flask(
        __name__,
        template_folder="theme/templates",
        static_folder="theme/static"
    )

    # Configuration
    app.config.from_object("app.config.Config")

    if config:
        app.config.update(config)
        
    login_manager.init_app(app)

    # Modules par défaut
    app.register_blueprint(home_bp)
    app.register_blueprint(auth_bp)

    return app