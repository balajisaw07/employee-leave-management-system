import logging
import os
from logging.handlers import RotatingFileHandler

from flask import Flask
from flask_wtf import CSRFProtect

csrf = CSRFProtect()


def create_app(config_object=None):
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    if config_object:
        app.config.from_object(config_object)
    else:
        from .config import Config
        app.config.from_object(Config)

    os.makedirs(app.config["LOG_DIR"], exist_ok=True)
    csrf.init_app(app)

    handler = RotatingFileHandler(os.path.join(app.config["LOG_DIR"], "client.log"),
                                  maxBytes=1_000_000, backupCount=3)
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    app.logger.setLevel(logging.INFO)
    app.logger.addHandler(handler)

    from .routes import client_bp
    app.register_blueprint(client_bp)

    app.logger.info("Client application started")
    return app
