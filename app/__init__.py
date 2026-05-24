from flask import Flask
from flask_login import LoginManager
from flask_socketio import SocketIO
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
login_manager = LoginManager()
socketio = SocketIO()

login_manager.login_view = "auth.login"


def create_app():
    app = Flask(__name__)
    app.config.from_object("app.config.Config")

    db.init_app(app)
    login_manager.init_app(app)
    socketio.init_app(app)

    from app.auth.routes import auth_bp
    from app.tasks.routes import tasks_bp
    from app.tasks.api import api_bp
    from app.analytics.routes import analytics_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(tasks_bp, url_prefix="/")
    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(analytics_bp, url_prefix="/analytics")

    with app.app_context():
        db.create_all()

    from app.socket import events  # noqa: F401

    return app


@login_manager.user_loader
def load_user(user_id):
    from app.models import User

    return User.query.get(int(user_id))
