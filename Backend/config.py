import logging
import os
import secrets
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.engine import URL, make_url


ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

# Les anciennes installations conservent leur URL dans le dossier de messagerie.
if not any(key in os.environ for key in ("DATABASE_URL", "DB_HOST", "DB_USER", "DB_PASSWORD")):
    for directory in (ROOT / "Backend" / "messageries", ROOT / "messageries"):
        if load_dotenv(directory / ".env"):
            break

DUREE_HOLD_MINUTES = 5
TOKEN_EXPIRE_MINUTES = 30
ALGORITHM = "HS256"
SECRET_KEY = os.getenv("JWT_SECRET") or os.getenv("SECRET_KEY")
if not SECRET_KEY:
    logging.warning("JWT_SECRET absent : clé temporaire, les sessions expireront au redémarrage.")
    SECRET_KEY = secrets.token_urlsafe(48)


def database_url() -> URL:
    if os.getenv("DATABASE_URL"):
        url = make_url(os.environ["DATABASE_URL"])
        if os.getenv("DATABASE_HOST"):
            url = url.set(host=os.environ["DATABASE_HOST"])
        return url
    return URL.create(
        "mysql+pymysql",
        username=os.getenv("DB_USER", "cinebook"),
        password=os.environ["DB_PASSWORD"],
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3308")),
        database=os.getenv("DB_NAME", "cinebook"),
    )
