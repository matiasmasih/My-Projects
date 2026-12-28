"""
ShopMate - Application Settings
Loads configuration from environment variables (.env file).
"""
import os
from dotenv import load_dotenv

# Load .env from project root
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(BASE_DIR, ".env"))


class Config:
    """Base configuration shared by all environments."""

    # Flask
    SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-fallback-key-change-me")
    FLASK_ENV = os.getenv("FLASK_ENV", "development")

    # CSRF - no time limit, uses same secret as session
    WTF_CSRF_TIME_LIMIT = None
    WTF_CSRF_SECRET_KEY = SECRET_KEY

    # Session cookie settings
    SESSION_COOKIE_SECURE = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    # Database (MariaDB)
    DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT = int(os.getenv("DB_PORT") or 3306)
    DB_NAME = os.getenv("DB_NAME", "shopmate_db")
    DB_USER = os.getenv("DB_USER", "shopmate_user")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")

    # SMTP
    SMTP_HOST = os.getenv("SMTP_HOST", "")
    SMTP_PORT = int(os.getenv("SMTP_PORT") or 587)
    SMTP_USER = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
    SMTP_FROM = os.getenv("SMTP_FROM", "")

    # Scheduler
    SCHEDULER_ENABLED = os.getenv("SCHEDULER_ENABLED", "true").lower() == "true"
    SCHEDULER_TIMEZONE = "Europe/Helsinki"

    # Uploads
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "app", "static", "images", "profiles")
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024  # 2 MB
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True


class TestingConfig(Config):
    TESTING = True
    SCHEDULER_ENABLED = False


config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig,
}
