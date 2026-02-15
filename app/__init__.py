from flask import Flask
from flask_cors import CORS


def create_app():
    app = Flask(
        __name__,
        static_folder="../frontend/static",
        template_folder="../frontend/templates",
    )
    app.config["SECRET_KEY"] = "change-me-in-production"
    CORS(app)

    from .routes import api, views

    app.register_blueprint(views.bp)
    app.register_blueprint(api.bp, url_prefix="/api")

    return app
