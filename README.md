# Welcount Newcomer Account

A small FastAPI and SQLite app for a newcomer EUR account. It tracks `balance` and `available_balance`, handles card holds and settlements, blocks overdrafts, and ignores duplicate `(reference, type)` requests.

## Run Locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the server:

```bash
uvicorn app.main:app --reload
```

Open:
- Web UI: `http://127.0.0.1:8000/`
- API docs: `http://127.0.0.1:8000/docs`

## Run Tests

```bash
pytest -v
```

## Out of Scope

- Login, auth, or multiple users
- Multi-currency support (only EUR)
- Canceling or expiring card holds
- Heavy frontend frameworks or cloud deployment

## Next Steps

- Run balance checks and inserts inside one SQLite write transaction for stricter concurrency safety.
- Add more edge-case tests for invalid amounts and transaction types.

## AI Usage

AI helped draft code, tests, and docs. I designed the `transactions` table, reviewed the logic, checked edge cases step by step before moving on, tested the UI and API, and ran `pytest`.
