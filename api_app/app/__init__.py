import logging
import os
from logging.handlers import RotatingFileHandler

from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_caching import Cache
from flask_jwt_extended import JWTManager


db = SQLAlchemy()
cache = Cache()
jwt = JWTManager()


def create_app(config_object=None):
    app = Flask(__name__)

    if config_object:
        app.config.from_object(config_object)
    else:
        from .config import Config
        app.config.from_object(Config)

    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config["LOG_DIR"], exist_ok=True)

    db.init_app(app)
    cache.init_app(app)
    jwt.init_app(app)

    configure_logging(app)

    from .routes.auth import auth_bp
    from .routes.leaves import leaves_bp
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(leaves_bp, url_prefix="/api/leaves")

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(500)
    def server_error(error):
        app.logger.exception("Unhandled server error")
        return jsonify({"error": "Internal server error"}), 500

    @jwt.unauthorized_loader
    def missing_token(reason):
        return jsonify({"error": "Authentication required"}), 401

    @jwt.invalid_token_loader
    def invalid_token(reason):
        return jsonify({"error": "Invalid or expired authentication token"}), 401

    @jwt.expired_token_loader
    def expired_token(header, payload):
        return jsonify({"error": "Authentication token has expired"}), 401

    with app.app_context():
        db.create_all()

    app.logger.info("API application started")
    return app


def configure_logging(app):
    handler = RotatingFileHandler(
        os.path.join(app.config["LOG_DIR"], "api.log"),
        maxBytes=1_000_000,
        backupCount=3,
    )
    handler.setFormatter(logging.Formatter(
        "%(asctime)s %(levelname)s %(name)s %(message)s"
    ))
    app.logger.setLevel(logging.INFO)
    app.logger.addHandler(handler)
