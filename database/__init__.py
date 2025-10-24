import psycopg2
from config import settings


def get_connection():
    """Tạo kết nối đến PostgreSQL database"""
    try:
        conn = psycopg2.connect(settings.database_url)
        return conn
    except Exception as e:
        print(f"❌ Lỗi kết nối database: {e}")
        raise

def get_cursor():
    """Tạo cursor từ connection"""
    conn = get_connection()
    return conn.cursor()

__all__ = ["get_connection", "get_cursor"]

