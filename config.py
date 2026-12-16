"""Settings jo .env file se aati hain."""
import os

from dotenv import load_dotenv

load_dotenv()


def _bool(name, default="false"):
    return os.getenv(name, default).strip().lower() in ("1", "true", "yes")


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-not-secret")
    ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    DAILY_LIMIT = int(os.getenv("DAILY_LIMIT", "10"))
    DAILY_SECONDS_LIMIT = int(os.getenv("DAILY_SECONDS_LIMIT", "600"))

    # Database (SQLite file "instance/music.db")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///music.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Google login (Google Cloud Console se milti hain)
    GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "")
    GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "")

    # Cookies: JavaScript inhein parh nahi sakti; online (https) par Secure on karein
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _bool("SESSION_COOKIE_SECURE")
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SECURE = _bool("SESSION_COOKIE_SECURE")
