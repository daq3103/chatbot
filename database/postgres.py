import psycopg2
from typing import Tuple
from config import settings


def get_connection():
    return psycopg2.connect(settings.database_url)


def get_cursor():
    conn = get_connection()
    return conn, conn.cursor()


