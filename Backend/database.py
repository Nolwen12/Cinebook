import pymysql
from pymysql.cursors import DictCursor

from config import (
    DB_HOST,
    DB_PORT,
    DB_NAME,
    DB_USER,
    DB_PASSWORD
)


def get_connection():
    return pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        cursorclass=DictCursor,
        charset="utf8mb4",
        autocommit=False,
        connect_timeout=5
    )



def get_db():
    connection = get_connection()

    try:
        yield connection
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

get_connexion = get_connection