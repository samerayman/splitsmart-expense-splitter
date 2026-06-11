# 💸 SplitSmart — shared expense splitter

A Splitwise-style app: create a group, add who-paid-what, and SplitSmart tells
everyone **the fewest payments needed to settle up**. Built to show clean
**relational data modelling** and a non-trivial **algorithm** behind a tidy
FastAPI backend.

![stack](https://img.shields.io/badge/frontend-React%20%2B%20TS-61dafb)
![stack](https://img.shields.io/badge/backend-FastAPI%20%2B%20SQLAlchemy-009688)

## Features
- 👥 Groups with members, expenses, and per-member shares
- ➗ Equal split among everyone or a chosen subset, with rounding handled cleanly
- ⚖️ **Net balance** per member (paid − owed)
- 🔄 **Debt simplification** — greedy algorithm reduces "who owes whom" to a short list of transfers
- 🧪 Pure-function algorithm tests + FastAPI integration tests
- 📜 Auto-generated OpenAPI docs at `/docs`

## The interesting bit
[`app/settle.py`](server/app/settle.py) turns a map of net balances into payments
by repeatedly matching the largest debtor with the largest creditor. The tests
prove two important properties: **money is conserved** (total paid == total
received) and **everyone ends at zero**. This is the kind of small, well-tested
algorithm that's great to walk through in an interview.

## Tech stack
| Layer | Tech |
|-------|------|
| Frontend | React 18, TypeScript, Vite |
| Backend | Python, FastAPI, SQLAlchemy 2.0, Pydantic v2 |
| Database | SQLite locally · PostgreSQL in Docker (one env var) |

## Run with Docker
```bash
docker compose up --build      # web on http://localhost:8082
```

## Run locally
```bash
# Backend (uses SQLite by default — no DB to install)
cd server
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload                        # http://localhost:8000  (docs at /docs)

# Frontend
cd client && npm install && npm run dev              # http://localhost:5175
```

## Tests
```bash
cd server && pytest
```

## API reference
| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/groups` | Create a group with members |
| GET | `/api/groups` | List groups |
| GET | `/api/groups/{id}` | Group + members |
| POST | `/api/groups/{id}/expenses` | Add an expense |
| GET | `/api/groups/{id}/expenses` | List expenses |
| GET | `/api/groups/{id}/summary` | Balances + minimal settlements |
