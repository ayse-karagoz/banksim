# BankSim

BankSim is a Django 5 portfolio project that simulates core retail banking flows with a server-rendered UI.
It combines account management, cross-currency transfers, a session-based market checkout flow, and admin-managed exchange rates in a small but realistic codebase.

## Stack

- Python 3.13 in local dev, designed for Python 3.12+
- Django 5.x
- HTMX-style partial updates via a local lightweight `htmx.min.js` shim
- Tailwind CSS via CDN
- SQLite for development
- PostgreSQL-ready configuration through `DATABASE_URL`

## Features

- Built-in Django auth with custom registration flow
- Auto-created `UserProfile` and `BankAccount` on signup
- Single-account model with `TRY` or `USD` base currency
- Dual-balance dashboard display with live mock FX conversion
- Atomic transfer service using `transaction.atomic()` and `select_for_update()`
- Exchange rate snapshots stored on cross-currency transactions
- Transaction history with direction, type, and date filters
- Session-based market cart with single-currency enforcement
- Atomic checkout flow that updates stock, balances, order records, and purchase transactions together
- Hidden system merchant accounts for market payments
- Django admin support for accounts, rates, products, orders, and transactions

## Project Structure

```text
banksim/
├── _agent/
├── apps/
│   ├── accounts/
│   ├── core/
│   ├── market/
│   └── transactions/
├── banksim/
│   └── settings/
├── fixtures/
├── requirements/
├── static/
├── templates/
└── tests/
```

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements/development.txt
cp .env.example .env
python manage.py migrate
python manage.py loaddata fixtures/demo_data.json
python manage.py runserver
```

## Demo Accounts

After loading `fixtures/demo_data.json`, you can log in with:

- `ayse_demo` / `DemoPass123`
- `mike_demo` / `DemoPass123`
- `admin_demo` / `DemoPass123`

## Running Tests

```bash
pytest --ds=banksim.settings.development -v --tb=short
```

## Architecture Notes

- Business rules live in service layers such as `TransactionService` and `MarketCheckoutService`.
- Exchange rates are directed pairs. `TRY -> USD` and `USD -> TRY` are stored separately.
- Purchase transactions always use a hidden system counterparty account instead of nullable receivers.
- Dashboard secondary balances are presentation-only and never persisted.
- Session cart shape:

```json
{"currency": "TRY|USD", "items": {"<product_id>": <qty>}}
```

## Production Notes

- `dj-database-url` powers `DATABASE_URL` parsing.
- `banksim.settings.production` enables secure cookies and HSTS defaults.
- PostgreSQL can be enabled by pointing `DATABASE_URL` to a PostgreSQL connection string.
