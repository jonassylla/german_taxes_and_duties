"""Flask Application Factory."""

from flask import Flask
from config import config


def create_app(config_name: str = "default") -> Flask:
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    from .routes import main
    app.register_blueprint(main)

    return app
