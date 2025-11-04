import os
from pathlib import Path
from datetime import timedelta

from dotenv import load_dotenv

# ------------------------
# ENV + PATH CONFIG
# ------------------------
load_dotenv()

PROJECT_ROOT = Path(__file__).parent.parent
DB_FILE = PROJECT_ROOT / "pretest.db"

BOT_TOKEN = os.getenv("BOT_TOKEN")

DB_URL = f"sqlite+aiosqlite:///{DB_FILE}"
DB_URL_SYNC = f"sqlite:///{DB_FILE}"

API_URL = 'localhost:8000'
# ------------------------
# REDIS CONFIG
# ------------------------
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")  # .env dan oladi yoki default localhost

# JWT Configuration
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production-min-32-chars")
JWT_ALGORITHM = "HS256"
JWT_ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
JWT_REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("JWT_REFRESH_TOKEN_EXPIRE_DAYS", "30"))

# API Configuration
API_RATE_LIMIT = int(os.getenv("API_RATE_LIMIT", "100"))  # requests per minute

# Payment Configuration
PAYMENT_ENABLED = os.getenv("PAYMENT_ENABLED", "true").lower() == "true"
PAYMENT_CURRENCY = os.getenv("PAYMENT_CURRENCY", "UZS")

# Multilingual Support
SUPPORTED_LANGUAGES = ["en", "uz", "ru"]
DEFAULT_LANGUAGE = "uz"

# Admin Settings
ADMIN_ONLY_ROUTES = ["/admin/*"]
OPERATOR_ONLY_ROUTES = ["/operator/*"]
GRAND_USER_ROUTES = ["/grand/*"]
