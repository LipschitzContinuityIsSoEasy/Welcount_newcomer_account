from fastapi.testclient import TestClient

from app.main import app, get_db_path


def make_client(tmp_path, name: str = "test.db") -> TestClient:
    """Create a TestClient bound to an isolated SQLite file inside tmp_path."""
    db_file = tmp_path / name
    # Override get_db_path so tests do not write to the default welcount.db
    app.dependency_overrides[get_db_path] = lambda: db_file
    return TestClient(app)


def teardown_function() -> None:
    """Reset dependency overrides after each test function finishes."""
    app.dependency_overrides.clear()


def test_account_starts_empty(tmp_path) -> None:
    """Verify a fresh database starts with zero balances and no transactions."""
    client = make_client(tmp_path, "empty.db")
    res = client.get("/account")

    assert res.status_code == 200
    data = res.json()
    assert data["balance_cents"] == 0
    assert data["available_balance_cents"] == 0
    assert data["transactions"] == []


def test_create_duplicate_and_insufficient_balance(tmp_path) -> None:
    """Verify valid creation (201), duplicate rejection (409), and balance guard (400)."""
    client = make_client(tmp_path, "flow.db")

    # 1. Valid incoming transfer of 5000 cents -> 201 Created
    ok_res = client.post(
        "/transactions",
        json={
            "reference": "tx_1",
            "type": "transfer",
            "amount_cents": 5000,
            "label": "Incoming transfer",
        },
    )
    assert ok_res.status_code == 201
    assert ok_res.json()["status"] == "settled"

    # 2. Duplicate reference + type -> 409 Conflict
    dup_res = client.post(
        "/transactions",
        json={
            "reference": "tx_1",
            "type": "transfer",
            "amount_cents": 5000,
            "label": "Duplicate transfer",
        },
    )
    assert dup_res.status_code == 409

    # 3. Pending card spend exceeding available balance -> 400 Bad Request
    over_res = client.post(
        "/transactions",
        json={
            "reference": "tx_2",
            "type": "card_pending",
            "amount_cents": -999999,
            "label": "Overdraft card hold",
        },
    )
    assert over_res.status_code == 400

    # 4. Failed transactions must not affect account balance or transaction history
    acc_res = client.get("/account")
    assert acc_res.status_code == 200
    acc = acc_res.json()
    assert acc["balance_cents"] == 5000
    assert acc["available_balance_cents"] == 5000
    assert len(acc["transactions"]) == 1


def test_pending_to_settled_releases_hold_and_updates_balance(tmp_path) -> None:
    """Verify pending hold lowers available balance, and settlement releases it."""
    client = make_client(tmp_path, "settlement.db")

    client.post(
        "/transactions",
        json={
            "reference": "tx_fund",
            "type": "transfer",
            "amount_cents": 5000,
            "label": "Initial funds",
        },
    )

    pending_res = client.post(
        "/transactions",
        json={
            "reference": "card_9",
            "type": "card_pending",
            "amount_cents": -2000,
            "label": "Hotel hold",
        },
    )
    assert pending_res.status_code == 201

    after_pending = client.get("/account").json()
    assert after_pending["balance_cents"] == 5000
    assert after_pending["available_balance_cents"] == 3000

    # Settled amount (-3500) is higher than pending hold (-2000),
    # but total balance (5000) covers it once the hold is released.
    settled_res = client.post(
        "/transactions",
        json={
            "reference": "card_9",
            "type": "card_settled",
            "amount_cents": -3500,
            "label": "Hotel settled",
        },
    )
    assert settled_res.status_code == 201

    after_settled = client.get("/account").json()
    assert after_settled["balance_cents"] == 1500
    assert after_settled["available_balance_cents"] == 1500
    statuses = {tx["type"]: tx["status"] for tx in after_settled["transactions"]}
    assert statuses["card_pending"] == "superseded"
    assert statuses["card_settled"] == "settled"
