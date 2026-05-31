"""Flask-Konfiguration."""

import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-key-steuern-2026")
    DEBUG = False


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    pass


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
