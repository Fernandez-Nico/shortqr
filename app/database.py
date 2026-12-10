from datetime import datetime, timezone
from pathlib import Path
import secrets
import sqlite3
import string

DB_PATH = Path(__file__).resolve().parent.parent / "shortqr.db"
ALPHABET = string.ascii_letters + string.digits


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS links (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                original_url TEXT NOT NULL,
                clicks INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def generate_unique_code(conn: sqlite3.Connection, length: int = 6) -> str:
    while True:
        code = "".join(secrets.choice(ALPHABET) for _ in range(length))
        exists = conn.execute("SELECT 1 FROM links WHERE code = ?", (code,)).fetchone()
        if not exists:
            return code


def create_short_link(original_url: str, custom_code: str | None = None) -> dict[str, object]:
    with get_connection() as conn:
        if custom_code:
            clean_code = custom_code.strip()
            exists = conn.execute("SELECT 1 FROM links WHERE code = ?", (clean_code,)).fetchone()
            if exists:
                raise ValueError(f"El alias '{clean_code}' ya está en uso.")
            code = clean_code
        else:
            code = generate_unique_code(conn)

        created_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        conn.execute(
            "INSERT INTO links (code, original_url, clicks, created_at) VALUES (?, ?, 0, ?)",
            (code, original_url, created_at),
        )
        conn.commit()
        return {
            "code": code,
            "original_url": original_url,
            "clicks": 0,
            "created_at": created_at,
        }


def get_all_links() -> list[dict[str, object]]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT code, original_url, clicks, created_at FROM links ORDER BY id DESC"
        ).fetchall()
        return [dict(row) for row in rows]


def resolve_and_increment(code: str) -> str | None:
    with get_connection() as conn:
        row = conn.execute("SELECT original_url FROM links WHERE code = ?", (code,)).fetchone()
        if not row:
            return None
        conn.execute("UPDATE links SET clicks = clicks + 1 WHERE code = ?", (code,))
        conn.commit()
        return str(row["original_url"])


def delete_link(code: str) -> bool:
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM links WHERE code = ?", (code,))
        conn.commit()
        return cur.rowcount > 0