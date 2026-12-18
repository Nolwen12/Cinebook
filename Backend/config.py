import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3308"))
DB_NAME = os.getenv("DB_NAME", "cinebook")
DB_USER = os.getenv("DB_USER", "cinebook")
DB_PASSWORD = os.environ["DB_PASSWORD"]