from flask import Blueprint, jsonify, request
from ..models.database import get_db
from datetime import datetime

transactions_bp = Blueprint("transactions", __name__)


@transactions_bp.route("/api/transactions", methods=["GET"])
def get_transactions():
    db = get_db()
    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 15))
    month = request.args.get("month", "")
    type_filter = request.args.get("type", "")
    member_filter = request.args.get("member", "")
    offset = (page - 1) * per_page

    filters = []
    params = []
    if month:
        filters.append("strftime('%Y-%m', t.date)=?")
        params.append(month)
    if type_filter:
        filters.append("t.type=?")
        params.append(type_filter)
    if member_filter:
        filters.append("t.member_id=?")
        params.append(member_filter)

    where = "WHERE " + " AND ".join(filters) if filters else ""

    total = db.execute(
        f"SELECT COUNT(*) FROM transactions t {where}", params
    ).fetchone()[0]

    rows = db.execute(f"""
        SELECT t.id, t.amount, t.type, t.description, t.date,
               m.name as member, m.avatar_color,
               c.name as category, c.icon, c.color
        FROM transactions t
        LEFT JOIN members m ON t.member_id=m.id
        LEFT JOIN categories c ON t.category_id=c.id
        {where}
        ORDER BY t.date DESC, t.created_at DESC
        LIMIT ? OFFSET ?
    """, params + [per_page, offset]).fetchall()

    return jsonify({
        "transactions": [dict(r) for r in rows],
        "total": total,
        "pages": (total + per_page - 1) // per_page,
        "page": page,
    })


@transactions_bp.route("/api/transactions", methods=["POST"])
def add_transaction():
    db = get_db()
    data = request.json
    db.execute(
        "INSERT INTO transactions (member_id, category_id, amount, type, description, date) VALUES (?,?,?,?,?,?)",
        (data["member_id"], data["category_id"], float(data["amount"]),
         data["type"], data.get("description", ""), data["date"])
    )
    db.commit()
    return jsonify({"success": True})


@transactions_bp.route("/api/transactions/<int:tid>", methods=["DELETE"])
def delete_transaction(tid):
    db = get_db()
    db.execute("DELETE FROM transactions WHERE id=?", (tid,))
    db.commit()
    return jsonify({"success": True})


@transactions_bp.route("/api/transactions/<int:tid>", methods=["PUT"])
def update_transaction(tid):
    db = get_db()
    data = request.json
    db.execute("""
        UPDATE transactions SET member_id=?, category_id=?, amount=?, type=?, description=?, date=?
        WHERE id=?
    """, (data["member_id"], data["category_id"], float(data["amount"]),
          data["type"], data.get("description", ""), data["date"], tid))
    db.commit()
    return jsonify({"success": True})


@transactions_bp.route("/api/categories")
def get_categories():
    db = get_db()
    rows = db.execute("SELECT * FROM categories ORDER BY type, name").fetchall()
    return jsonify([dict(r) for r in rows])

