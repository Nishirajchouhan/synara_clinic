from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate


# ================= DATABASE =================
db = SQLAlchemy()


# ================= LOGIN MANAGER =================
login_manager = LoginManager()
login_manager.session_protection = "strong"


# ================= MIGRATION =================
migrate = Migrate()