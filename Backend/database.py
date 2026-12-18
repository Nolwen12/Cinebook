import pymysql
from pymysql.cursors import DictCursor

from pymysql.constants import CLIENT

from Backend.config import database_url


def get_connection():
    url = database_url()
    return pymysql.connect(
        **url.translate_connect_args(username="user"),
        client_flag=CLIENT.FOUND_ROWS,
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