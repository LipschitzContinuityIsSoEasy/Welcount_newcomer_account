import sqlite3
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "welcount.db"


def get_connection(db_path: Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path = DEFAULT_DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reference TEXT NOT NULL,
                type TEXT NOT NULL CHECK (type IN ('transfer', 'card_pending', 'card_settled')),
                amount_cents INTEGER NOT NULL,
                label TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(reference, type)
            )
            """
        )
        conn.commit()


def calculate_balances(rows: list[sqlite3.Row]) -> tuple[int, int]:
    settled_refs = {row["reference"] for row in rows if row["type"] == "card_settled"}

    balance_cents = 0
    available_cents = 0

    for row in rows:
        tx_type = row["type"]
        amount = row["amount_cents"]
        ref = row["reference"]

        if tx_type in ("transfer", "card_settled"):
            balance_cents += amount
            available_cents += amount
        elif tx_type == "card_pending":
            if ref not in settled_refs:
                available_cents += amount

    return balance_cents, available_cents
