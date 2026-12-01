from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.db import AccountState, get_account_state

app = FastAPI(title="Welcount Newcomer Account")


class CreateTransactionRequest(BaseModel):
    reference: str = Field(..., min_length=1)
    type: str
    amount_cents: int
    label: str | None = None


@app.get("/account", response_model=AccountState)
def read_account() -> AccountState:
    return get_account_state()
