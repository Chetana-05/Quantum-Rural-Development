import os

from flask import Flask
from flask_cors import CORS

from config import Config


def create_app() -> Flask:
    app = Flask(
        __name__,
        template_folder="../frontend/templates",
        static_folder="../frontend/static",
    )
    app.config.from_object(Config)

    # Allow frontend clients to call REST endpoints after cloud deployment.
    cors_origin = os.getenv("FRONTEND_ORIGIN", "*")
    CORS(app, resources={r"/api/*": {"origins": cors_origin}})

    from backend.routes import main_bp

    app.register_blueprint(main_bp)
    return app
