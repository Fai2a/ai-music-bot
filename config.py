"""Settings jo .env file se aati hain."""
import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-not-secret")
    ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    DAILY_LIMIT = int(os.getenv("DAILY_LIMIT", "10"))
    DAILY_SECONDS_LIMIT = int(os.getenv("DAILY_SECONDS_LIMIT", "600"))
