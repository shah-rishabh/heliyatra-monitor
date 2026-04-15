import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Project root
PROJECT_DIR = Path(__file__).parent

# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

# Heli Yatra Auth
AUTH_COOKIE = os.getenv("HELIYATRA_AUTH_COOKIE", "")
AUTH_STATE_FILE = PROJECT_DIR / "auth_state.json"

# Heli Yatra Configuration
HELIYATRA_URL = "https://www.heliyatra.irctc.co.in"
DATE_SELECT_URL = (
    "https://www.heliyatra.irctc.co.in/app/trip/date-select"
    "?registrationId=665358392182&destinationId=167903176039829108"
)
TARGET_DATE = "2026-06-05"  # June 5th, 2026
TARGET_HELIPAD = "Sersi"
TARGET_DESTINATION = "Kedarnath"

# Check interval in seconds (1 minute)
CHECK_INTERVAL = 60
