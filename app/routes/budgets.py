from flask import Blueprint, jsonify, request
from ..models.database import get_db
from datetime import datetime

budgets_bp = Blueprint("budgets", __name__)


@budgets_bp.route("/api/budgets", methods=["GET"])
def get_budgets():
    db = get_db()
    month = request.args.get("month", datetime.now().strftime("%Y-%m"))

    rows = db.execute("""
        SELECT b.id, b.amount as budget, b.month,
               c.id as category_id, c.name, c.icon, c.color,
               COALESCE(SUM(t.amount),0) as spent
        FROM budgets b
        JOIN categories c ON b.category_id=c.id
        LEFT JOIN transactions t ON t.category_id=c.id
            AND t.type='expense'
            AND strftime('%Y-%m', t.date)=b.month
        WHERE b.month=?
        GROUP BY b.id
        ORDER BY c.name
    """, (month,)).fetchall()

    return jsonify([dict(r) for r in rows])


@budgets_bp.route("/api/budgets", methods=["POST"])
def set_budget():
    db = get_db()
    data = request.json
    existing = db.execute(
        "SELECT id FROM budgets WHERE category_id=? AND month=?",
        (data["category_id"], data["month"])
    ).fetchone()
    if existing:
        db.execute("UPDATE budgets SET amount=? WHERE id=?",
                   (float(data["amount"]), existing["id"]))
    else:
        db.execute("INSERT INTO budgets (category_id, amount, month) VALUES (?,?,?)",
                   (data["category_id"], float(data["amount"]), data["month"]))
    db.commit()
    return jsonify({"success": True})


@budgets_bp.route("/api/budgets/<int:bid>", methods=["DELETE"])
def delete_budget(bid):
    db = get_db()
    db.execute("DELETE FROM budgets WHERE id=?", (bid,))
    db.commit()
    return jsonify({"success": True})

