# Family Budget Tracker 🏠

A professional Flask-based family income & expense tracker with a sleek dark UI, real-time AJAX updates, and SQLite storage.

## Features

- 📊 **Dashboard** — KPI cards, 6-month trend chart, expense donut chart, member summaries
- 💳 **Transactions** — Add/delete income & expenses, pagination, filters by type/member/month
- 🎯 **Budgets** — Set monthly spending limits per category with visual progress bars
- 👨‍👩‍👧 **Members** — Manage family members with color avatars
- ⚡ **No page reloads** — All interactions via fetch/AJAX (SPA-like)
- 🎨 **Dark glass UI** — TailwindCSS + Chart.js, professional design

## Project Structure

```
family_tracker/
├── run.py                   # Entry point
├── requirements.txt
├── instance/
│   └── family_tracker.db    # SQLite database (auto-created)
└── app/
    ├── __init__.py          # App factory
    ├── models/
    │   └── database.py      # DB init, connection, seeding
    ├── routes/
    │   ├── dashboard.py     # /api/dashboard/summary
    │   ├── transactions.py  # /api/transactions CRUD
    │   ├── budgets.py       # /api/budgets CRUD
    │   └── members.py       # /api/members CRUD
    └── templates/
        └── pages/
            └── dashboard.html  # Single-page app shell
```

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
python run.py
```

Then open http://localhost:5000 in your browser.

## Default Data

On first run, the DB is seeded with:
- **3 members**: Dad, Mum, Family
- **15 categories**: Salary, Groceries, Rent, Transport, etc.

## Extending

- Add categories: insert into `categories` table directly
- Change currency: search for `KES` in `dashboard.html` and replace
- Add more chart types: use Chart.js in the `<script>` section

