import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # ================= SECURITY =================
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-this")

    # ================= DATABASE =================
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "sqlite:///" + os.path.join(BASE_DIR, "synara.db")
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ================= PERFORMANCE =================
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True
    }