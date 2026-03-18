import random
import string

from src.config.mysql_connection import get_mysql_connection


def _random_code(length: int = 6) -> str:
    return "".join(random.choice(string.ascii_letters + string.digits) for _ in range(length))


class MySqlLink:
    def __init__(self):
        self._ensure_table_exists()

    def _ensure_table_exists(self) -> None:
        conn = get_mysql_connection()
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    CREATE TABLE IF NOT EXISTS links (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        original_url TEXT NOT NULL,
                        short_code VARCHAR(16) NOT NULL UNIQUE,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                    """
                )

    def insert_link(self, original_url: str) -> dict:
        """Insert a new long URL and return the created row."""
        conn = get_mysql_connection()
        short_code = _random_code(6)

        # Ensure uniqueness by retrying a few times.
        for _ in range(5):
            try:
                with conn:
                    with conn.cursor() as cursor:
                        cursor.execute(
                            "INSERT INTO links (original_url, short_code) VALUES (%s, %s)",
                            (original_url, short_code),
                        )
                        link_id = cursor.lastrowid
                    conn.commit()
                return {"id": link_id, "short_code": short_code}
            except Exception:
                conn.rollback()
                short_code = _random_code(6)

        # Fallback: insert without a code and update it later.
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO links (original_url, short_code) VALUES (%s, %s)",
                    (original_url, short_code),
                )
                link_id = cursor.lastrowid
            conn.commit()
        return {"id": link_id, "short_code": short_code}

    def get_by_code(self, short_code: str) -> dict | None:
        conn = get_mysql_connection()
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT id, original_url, short_code FROM links WHERE short_code = %s",
                    (short_code,),
                )
                return cursor.fetchone()

    def get_by_original(self, original_url: str) -> dict | None:
        """Return a link row by its original URL (if it exists)."""
        conn = get_mysql_connection()
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT id, original_url, short_code FROM links WHERE original_url = %s",
                    (original_url,),
                )
                return cursor.fetchone()

    def list_links(self) -> list[dict]:
        conn = get_mysql_connection()
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT id, original_url, short_code, created_at FROM links ORDER BY created_at DESC"
                )
                return cursor.fetchall()
