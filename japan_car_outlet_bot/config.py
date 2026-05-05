import os
from dotenv import load_dotenv
load_dotenv()

META_PAGE_ACCESS_TOKEN: str = os.environ["META_PAGE_ACCESS_TOKEN"]
META_VERIFY_TOKEN: str = os.environ["META_VERIFY_TOKEN"]
META_APP_SECRET: str = os.getenv("META_APP_SECRET", "")

GOOGLE_API_KEY: str = os.environ["GOOGLE_API_KEY"]

LLM_MODEL: str = os.getenv("LLM_MODEL", "gemini-2.5-pro-preview-05-06")
LLM_FAST_MODEL: str = os.getenv("LLM_FAST_MODEL", "gemini-2.0-flash")
LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.3"))

DEALER_NAME: str = os.getenv("DEALER_NAME", "Japan Car Outlet")
DEALER_CITY: str = os.getenv("DEALER_CITY", "Ireland")
DEALER_PHONE: str = os.getenv("DEALER_PHONE", "+353 1 234 5678")
DEALER_ADDRESS: str = os.getenv("DEALER_ADDRESS", "Ireland")
DEALER_WEBSITE: str = os.getenv("DEALER_WEBSITE", "https://japancaroutlet.ie")
DEALER_EMAIL: str = os.getenv("DEALER_EMAIL", "info@japancaroutlet.ie")
