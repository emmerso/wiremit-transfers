# Wiremit transfers service

A small API for sending USD to saved recipients.
Built with Django, Django REST Framework and PostgreSQL.

Fee: 3% of the amount, minimum USD 2.00. Amounts: USD 10 to USD 1,000.

## Start the service

You need Docker with Docker Compose.

```bash
cp .env.example .env        # then change the password and secret key
docker compose up --build
```

- API: http://localhost:8000
- Swagger docs (try the endpoints in the browser): http://localhost:8000/docs
  (the Swagger page loads its files from a CDN, so it needs internet access)

The schema and sample data load the first time the database is created.
To start again from a clean database: `docker compose down -v`.

## Run without building the API image

Only the database runs in Docker. Django runs in a virtual environment (Python 3.12 or newer).

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
docker compose up -d db
set -a; source .env; set +a      # load the settings into this terminal
python manage.py test
python manage.py runserver 0.0.0.0:8000
```

## Run the tests

```bash
docker compose run --rm api python manage.py test
```

## Run the SQL queries

```bash
docker compose exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -f /queries.sql'
```

## Endpoints

| Method | Path | Result |
|---|---|---|
| GET | `/health` | 200 `{"status": "ok"}`, or 503 if the database is unreachable |
| POST | `/transfers` | 201 with the new transfer, or 400 |
| GET | `/transfers/{id}` | 200, or 404 |
| PATCH | `/transfers/{id}/cancel` | 200, 404, or 409 if not PENDING |
| GET | `/customers/{id}/transfers?status=PENDING` | 200 newest first, 400 for a bad status, or 404 |

```bash
curl -X POST http://localhost:8000/transfers \
  -H "Content-Type: application/json" \
  -d '{"customerId": 1, "recipientId": 1, "amount": "100.00"}'
```

## Where I focused

I focused on the **backend and database**: validation, correct handling of money,
clear error codes and tests.

- Money is `Decimal` in Python and `NUMERIC` in PostgreSQL, never a float.
- The database enforces the rules too (amount range, status values,
  `total = amount + fee`, and the recipient belonging to the sender).
- Cancelling is a single conditional `UPDATE`, so two requests cannot both cancel.
- `schema.sql` is the single source of truth. The test database is built from it.

## What was wrong with the original fee function

1. It multiplied by `0.3` (30%) instead of `0.03` (3%).
2. `fee == 2` compares instead of assigning, so the minimum was never applied.
3. `round(fee)` rounded to whole dollars and lost the cents.
4. It was written for floating point numbers, which are not exact for money.

The fixed version is in `transfers/fees.py`.

## Assumptions

- Fees are rounded to the nearest cent, with halves rounded up.
- Amounts with more than two decimal places are rejected.
- An unknown customer or recipient in `POST /transfers` returns 400, because the input is invalid.
- The monthly totals query counts only PAID transfers, because no money has moved for
  PENDING, FAILED or CANCELLED ones. "This month" means the calendar month in Harare time.
- I built and ran the project in GitHub Codespaces.
- "Never sent a transfer" means the customer has no transfer rows of any status.
- There is no authentication, because the brief does not ask for it.

## What I would do next

- Add authentication, so customers can only see and cancel their own transfers.
- Add idempotency keys, so a retried `POST` cannot create a duplicate transfer.
- Add pagination to the transfer list.
- Keep an audit log of status changes.
- Use Django migrations or a migration tool for later schema changes.
