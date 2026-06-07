from flask import Blueprint, render_template, jsonify, request
from ..models.database import get_db
from datetime import datetime

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
def index():
    return render_template("pages/dashboard.html")


@dashboard_bp.route("/api/dashboard/summary")
def summary():
    db = get_db()
    month = request.args.get("month", datetime.now().strftime("%Y-%m"))

    total_income = db.execute(
        "SELECT COALESCE(SUM(amount),0) as total FROM transactions WHERE type='income' AND strftime('%Y-%m', date)=?",
        (month,)
    ).fetchone()["total"]

    total_expense = db.execute(
        "SELECT COALESCE(SUM(amount),0) as total FROM transactions WHERE type='expense' AND strftime('%Y-%m', date)=?",
        (month,)
    ).fetchone()["total"]

    # Monthly trend (last 6 months)
    trend = db.execute("""
        SELECT strftime('%Y-%m', date) as month,
               SUM(CASE WHEN type='income' THEN amount ELSE 0 END) as income,
               SUM(CASE WHEN type='expense' THEN amount ELSE 0 END) as expense
        FROM transactions
        GROUP BY strftime('%Y-%m', date)
        ORDER BY month DESC LIMIT 6
    """).fetchall()

    # Category breakdown for expenses
    cat_breakdown = db.execute("""
        SELECT c.name, c.color, c.icon, COALESCE(SUM(t.amount),0) as total
        FROM categories c
        LEFT JOIN transactions t ON t.category_id=c.id
            AND t.type='expense'
            AND strftime('%Y-%m', t.date)=?
        WHERE c.type='expense'
        GROUP BY c.id
        ORDER BY total DESC
        LIMIT 6
    """, (month,)).fetchall()

    # Per member summary
    members = db.execute("""
        SELECT m.name, m.avatar_color,
               COALESCE(SUM(CASE WHEN t.type='income' THEN t.amount ELSE 0 END),0) as income,
               COALESCE(SUM(CASE WHEN t.type='expense' THEN t.amount ELSE 0 END),0) as expense
        FROM members m
        LEFT JOIN transactions t ON t.member_id=m.id AND strftime('%Y-%m', t.date)=?
        GROUP BY m.id
    """, (month,)).fetchall()

    # Recent transactions
    recent = db.execute("""
        SELECT t.id, t.amount, t.type, t.description, t.date,
               m.name as member, m.avatar_color,
               c.name as category, c.icon, c.color
        FROM transactions t
        LEFT JOIN members m ON t.member_id=m.id
        LEFT JOIN categories c ON t.category_id=c.id
        ORDER BY t.created_at DESC LIMIT 8
    """).fetchall()

    return jsonify({
        "total_income": total_income,
        "total_expense": total_expense,
        "balance": total_income - total_expense,
        "savings_rate": round((total_income - total_expense) / total_income * 100, 1) if total_income > 0 else 0,
        "trend": [dict(r) for r in reversed(trend)],
        "category_breakdown": [dict(r) for r in cat_breakdown],
        "members": [dict(r) for r in members],
        "recent": [dict(r) for r in recent],
    })

