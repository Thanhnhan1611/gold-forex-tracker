"""SQLite database initialization and data access layer."""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIR / "market_data.db"


def get_connection():
    """Return a SQLite connection, creating the data directory if needed."""
    import sqlite3

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DATABASE_PATH)
