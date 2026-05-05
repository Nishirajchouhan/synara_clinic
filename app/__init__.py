from flask import Flask
from config import Config

from .extensions import db, login_manager, migrate


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # ================= EXTENSIONS =================
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "warning"

    # ================= BLUEPRINTS =================
    from .auth import auth
    from .main import main

    app.register_blueprint(auth)
    app.register_blueprint(main)

    # ================= SECURITY HEADERS =================
    @app.after_request
    def set_secure_headers(response):
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        return response

    return app