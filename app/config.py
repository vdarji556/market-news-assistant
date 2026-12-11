import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database configuration
DATABASE_PATH = BASE_DIR / os.getenv(
    "DATABASE_PATH",
    "data/market_news.db"
)

# News feed configuration
FEED_URL = os.getenv(
    "FEED_URL",
    "http://localhost:9000"
)

FEED_API_KEY = os.getenv(
    "FEED_API_KEY",
    "demo-key"
)

# Request configuration
REQUEST_TIMEOUT = int(
    os.getenv("REQUEST_TIMEOUT", "10")
)

MAX_RETRIES = int(
    os.getenv("MAX_RETRIES", "5")
)

# AI configuration
LLM_MODE = os.getenv(
    "LLM_MODE",
    "rules"
).strip().lower()

GEMINI_API_KEY = os.getenv(
    "GEMINI_API_KEY",
    ""
)

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
)

LLM_TIMEOUT = int(
    os.getenv("LLM_TIMEOUT", "15")
)

# Check whether Gemini is enabled
AI_ENABLED = (
    LLM_MODE == "gemini"
    and bool(GEMINI_API_KEY.strip())
)