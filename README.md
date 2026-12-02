# Welcount Newcomer Account

A small FastAPI and SQLite app for a newcomer EUR account. It tracks `balance` and `available_balance`, handles card holds and settlements, blocks overdrafts, and ignores duplicate `(reference, type)` requests.

## Run Locally

Optional: create and activate a virtual environment first:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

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

Run the test suite from the project root:

```bash
pytest -v
```

If you use a virtual environment and want to make sure tests run inside that environment's Python interpreter:

```bash
python -m pytest -v
```

## Out of Scope

- Login, auth, or multiple users
- Multi-currency support (only EUR)
- Canceling or expiring card holds
- Heavy frontend frameworks or cloud deployment

## What I Would Do Next

- Run balance checks and inserts inside a single SQLite write transaction so concurrent requests cannot read stale balances at the same time.
- Add more edge-case tests for invalid amounts and transaction types.
- Add multi-language support to help newcomers understand every detail.
- Improve UI/UX design for clearer layout.
- Add accessibility controls for text zooming and voice assistance.

## AI Usage

AI helped draft code, tests, and docs. I designed the `transactions` table, reviewed the logic, checked edge cases step by step before moving on, tested the UI and API, and ran `pytest`.
