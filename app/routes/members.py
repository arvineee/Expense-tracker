from flask import Blueprint, jsonify, request
from ..models.database import get_db

members_bp = Blueprint("members", __name__)


@members_bp.route("/api/members", methods=["GET"])
def get_members():
    db = get_db()
    rows = db.execute("SELECT * FROM members ORDER BY name").fetchall()
    return jsonify([dict(r) for r in rows])


@members_bp.route("/api/members", methods=["POST"])
def add_member():
    db = get_db()
    data = request.json
    db.execute("INSERT INTO members (name, avatar_color) VALUES (?,?)",
               (data["name"], data.get("avatar_color", "#6366f1")))
    db.commit()
    return jsonify({"success": True})


@members_bp.route("/api/members/<int:mid>", methods=["DELETE"])
def delete_member(mid):
    db = get_db()
    db.execute("DELETE FROM members WHERE id=?", (mid,))
    db.commit()
    return jsonify({"success": True})

