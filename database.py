"""SQLite persistence layer for Gold & Forex Tracker.

The UI must call this module instead of issuing SQL directly.
All timestamps are stored as ISO-8601 strings.
"""

from pathlib import Path
import sqlite3
from contextlib import contextmanager
from typing import Any, Iterator

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIR / "market_data.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS market_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_type TEXT NOT NULL CHECK (asset_type IN ('GOLD', 'FX')),
    symbol TEXT NOT NULL,
    name TEXT NOT NULL,
    price REAL NOT NULL CHECK (price > 0),
    unit TEXT NOT NULL DEFAULT '',
    currency TEXT NOT NULL DEFAULT 'VND',
    source TEXT NOT NULL,
    observed_at TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_market_asset_time
ON market_data(asset_type, symbol, observed_at);
"""


def get_connection() -> sqlite3.Connection:
    """Return a row-aware SQLite connection and ensure the schema exists."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH, timeout=15)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA)
    return connection


@contextmanager
def db_connection() -> Iterator[sqlite3.Connection]:
    """Provide a connection that always commits/rolls back and closes."""
    connection = get_connection()
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database() -> None:
    """Create the database and required tables."""
    with db_connection():
        pass


def get_market_data(
    asset_type: str | None = None,
    symbol: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    limit: int | None = None,
) -> pd.DataFrame:
    """Return market observations as a DataFrame, newest first."""
    query = "SELECT * FROM market_data WHERE 1=1"
    params: list[Any] = []
    if asset_type and asset_type != "ALL":
        query += " AND asset_type = ?"
        params.append(asset_type)
    if symbol and symbol != "ALL":
        query += " AND symbol = ?"
        params.append(symbol)
    if start_date:
        query += " AND date(observed_at) >= date(?)"
        params.append(start_date)
    if end_date:
        query += " AND date(observed_at) <= date(?)"
        params.append(end_date)
    query += " ORDER BY datetime(observed_at) DESC, id DESC"
    if limit:
        query += " LIMIT ?"
        params.append(int(limit))
    with db_connection() as connection:
        rows = connection.execute(query, params).fetchall()
    return pd.DataFrame([dict(row) for row in rows])


def add_market_data(
    asset_type: str,
    symbol: str,
    name: str,
    price: float,
    unit: str,
    currency: str,
    source: str,
    observed_at: str,
    note: str = "",
) -> int:
    """Insert one observation and return its row ID."""
    values = (
        asset_type.upper().strip(),
        symbol.upper().strip(),
        name.strip(),
        float(price),
        unit.strip(),
        currency.upper().strip(),
        source.strip(),
        observed_at.strip(),
        note.strip(),
    )
    if values[0] not in {"GOLD", "FX"}:
        raise ValueError("asset_type phải là GOLD hoặc FX.")
    if not values[1] or not values[2] or not values[6] or not values[7]:
        raise ValueError("Mã, tên, nguồn và thời điểm là bắt buộc.")
    if values[3] <= 0:
        raise ValueError("Giá phải lớn hơn 0.")
    with get_connection() as connection:
        cursor = connection.execute(
            """INSERT INTO market_data
            (asset_type, symbol, name, price, unit, currency, source, observed_at, note)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            values,
        )
        return int(cursor.lastrowid)


def update_market_data(record_id: int, **fields: Any) -> None:
    """Update supported fields for an existing observation."""
    allowed = {
        "asset_type", "symbol", "name", "price", "unit",
        "currency", "source", "observed_at", "note",
    }
    updates = {key: value for key, value in fields.items() if key in allowed}
    if not updates:
        return
    if "price" in updates and float(updates["price"]) <= 0:
        raise ValueError("Giá phải lớn hơn 0.")
    if "asset_type" in updates:
        updates["asset_type"] = str(updates["asset_type"]).upper()
        if updates["asset_type"] not in {"GOLD", "FX"}:
            raise ValueError("asset_type phải là GOLD hoặc FX.")
    assignments = ", ".join(f"{column} = ?" for column in updates)
    values = list(updates.values()) + [int(record_id)]
    with get_connection() as connection:
        cursor = connection.execute(
            f"UPDATE market_data SET {assignments} WHERE id = ?", values
        )
        if cursor.rowcount == 0:
            raise ValueError(f"Không tìm thấy bản ghi #{record_id}.")


def delete_market_data(record_id: int) -> None:
    """Delete one observation by its ID."""
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM market_data WHERE id = ?", (int(record_id),)
        )
        if cursor.rowcount == 0:
            raise ValueError(f"Không tìm thấy bản ghi #{record_id}.")


def get_distinct_symbols(asset_type: str | None = None) -> list[str]:
    """Return symbols currently present in the database."""
    query = "SELECT DISTINCT symbol FROM market_data"
    params: tuple[Any, ...] = ()
    if asset_type and asset_type != "ALL":
        query += " WHERE asset_type = ?"
        params = (asset_type,)
    query += " ORDER BY symbol"
    with get_connection() as connection:
        rows = connection.execute(query, params).fetchall()
    return [str(row["symbol"]) for row in rows]


def get_record_count() -> int:
    with get_connection() as connection:
        row = connection.execute("SELECT COUNT(*) AS total FROM market_data").fetchone()
    return int(row["total"])
