from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.db import AccountState, TransactionItem, get_account_state, record_transaction

app = FastAPI(title="Welcount Newcomer Account")


class CreateTransactionRequest(BaseModel):
    reference: str = Field(..., min_length=1, pattern=r"\S")
    type: str
    amount_cents: int
    label: str | None = None


@app.get("/account", response_model=AccountState)
def read_account() -> AccountState:
    return get_account_state()


@app.post("/transactions", response_model=TransactionItem, status_code=201)
def create_transaction(payload: CreateTransactionRequest) -> TransactionItem:
    try:
        return record_transaction(
            reference=payload.reference,
            tx_type=payload.type,
            amount_cents=payload.amount_cents,
            label=payload.label,
        )
    except ValueError as exc:
        msg = str(exc)
        is_duplicate = any(
            token in msg.lower()
            for token in ("duplicate", "already exists", "unique")
        )
        status_code = 409 if is_duplicate else 400
        raise HTTPException(status_code=status_code, detail=msg) from exc
