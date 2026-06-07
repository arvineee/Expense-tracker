import sqlite3
from flask import g


def get_db(app=None):
    from flask import current_app
    _app = app or current_app
    if "db" not in g:
        g.db = sqlite3.connect(
            _app.config["DATABASE"],
            detect_types=sqlite3.PARSE_DECLTYPES,
        )
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(app):
    import os
    os.makedirs("instance", exist_ok=True)

    conn = sqlite3.connect(app.config["DATABASE"])
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            avatar_color TEXT DEFAULT '#6366f1',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            type TEXT NOT NULL CHECK(type IN ('income','expense')),
            icon TEXT DEFAULT '💰',
            color TEXT DEFAULT '#6366f1'
        );

        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER,
            category_id INTEGER,
            amount REAL NOT NULL,
            type TEXT NOT NULL CHECK(type IN ('income','expense')),
            description TEXT,
            date TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (member_id) REFERENCES members(id),
            FOREIGN KEY (category_id) REFERENCES categories(id)
        );

        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            month TEXT NOT NULL,
            FOREIGN KEY (category_id) REFERENCES categories(id)
        );
    """)

    # Seed default members if empty
    existing = cursor.execute("SELECT COUNT(*) FROM members").fetchone()[0]
    if existing == 0:
        cursor.executemany("INSERT INTO members (name, avatar_color) VALUES (?, ?)", [
            ("Dad", "#6366f1"),
            ("Mum", "#ec4899"),
            ("Family", "#10b981"),
        ])

    # Seed default categories if empty
    existing_cats = cursor.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
    if existing_cats == 0:
        cursor.executemany("INSERT INTO categories (name, type, icon, color) VALUES (?, ?, ?, ?)", [
            ("Salary", "income", "💼", "#10b981"),
            ("Business", "income", "🏪", "#6366f1"),
            ("Freelance", "income", "💻", "#8b5cf6"),
            ("Investment", "income", "📈", "#06b6d4"),
            ("Other Income", "income", "💰", "#f59e0b"),
            ("Food & Groceries", "expense", "🛒", "#ef4444"),
            ("Rent/Mortgage", "expense", "🏠", "#f97316"),
            ("Transport", "expense", "🚗", "#eab308"),
            ("Utilities", "expense", "⚡", "#14b8a6"),
            ("Healthcare", "expense", "🏥", "#ec4899"),
            ("Education", "expense", "📚", "#6366f1"),
            ("Entertainment", "expense", "🎬", "#8b5cf6"),
            ("Clothing", "expense", "👕", "#f43f5e"),
            ("Savings", "expense", "🏦", "#10b981"),
            ("Other Expense", "expense", "💸", "#6b7280"),
        ])

    conn.commit()
    conn.close()
    app.teardown_appcontext(close_db)

