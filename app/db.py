import sqlite3
from pathlib import Path
from typing import Any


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


def get_account_state(db_path: Path = DEFAULT_DB_PATH) -> dict[str, Any]:
    init_db(db_path)
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT id, reference, type, amount_cents, label, created_at
            FROM transactions
            ORDER BY id DESC
            """
        ).fetchall()

    settled_refs = {row["reference"] for row in rows if row["type"] == "card_settled"}
    balance_cents, available_cents = calculate_balances(rows)

    transactions = []
    for row in rows:
        tx_type = row["type"]
        ref = row["reference"]
        is_pending_active = tx_type == "card_pending" and ref not in settled_refs
        transactions.append(
            {
                "id": row["id"],
                "reference": ref,
                "type": tx_type,
                "amount": round(row["amount_cents"] / 100, 2),
                "amount_cents": row["amount_cents"],
                "label": row["label"] or "",
                "created_at": row["created_at"],
                "status": "pending" if is_pending_active else "settled",
            }
        )

    return {
        "currency": "EUR",
        "balance": round(balance_cents / 100, 2),
        "available_balance": round(available_cents / 100, 2),
        "balance_cents": balance_cents,
        "available_balance_cents": available_cents,
        "transactions": transactions,
    }
