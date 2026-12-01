import os
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from app.db import (
    DEFAULT_DB_PATH,
    AccountState,
    TransactionItem,
    get_account_state,
    record_transaction,
)

app = FastAPI(title="Welcount Newcomer Account")
TEMPLATE_PATH = Path(__file__).resolve().parent / "static" / "index.html"


class CreateTransactionRequest(BaseModel):
    reference: str = Field(..., min_length=1, pattern=r"\S")
    type: str
    amount_cents: int
    label: str | None = None


def get_db_path() -> Path:
    env_path = os.getenv("WELCOUNT_DB_PATH")
    if env_path:
        return Path(env_path)
    return DEFAULT_DB_PATH


@app.get("/", response_class=HTMLResponse)
def read_index() -> HTMLResponse:
    return HTMLResponse(content=TEMPLATE_PATH.read_text(encoding="utf-8"))


@app.get("/account", response_model=AccountState)
def read_account(db_path: Path = Depends(get_db_path)) -> AccountState:
    return get_account_state(db_path=db_path)


@app.post("/transactions", response_model=TransactionItem, status_code=201)
def create_transaction(
    payload: CreateTransactionRequest,
    db_path: Path = Depends(get_db_path),
) -> TransactionItem:
    try:
        return record_transaction(
            reference=payload.reference,
            tx_type=payload.type,
            amount_cents=payload.amount_cents,
            label=payload.label,
            db_path=db_path,
        )
    except ValueError as exc:
        msg = str(exc)
        is_duplicate = any(
            token in msg.lower()
            for token in ("duplicate", "already exists", "unique")
        )
        status_code = 409 if is_duplicate else 400
        raise HTTPException(status_code=status_code, detail=msg) from exc
