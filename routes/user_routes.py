import requests
from flask import Blueprint, request, jsonify
from d1_client import d1_get, d1_patch, d1_delete, d1_post


user_bp = Blueprint('users', __name__)


@user_bp.route("/users", methods=["GET"])
def fetch_users():
    try:
        result = d1_get("/api/users")
        return jsonify(result.get("users", [])), 200

    except Exception as e:
        print(f"D1 fetch users error: {e}")
        return jsonify({"error": "Unable to fetch users"}), 502


@user_bp.route("/users/<int:user_id>/status", methods=["PATCH"])
def toggle_user_status(user_id):
    try:
        data = request.get_json() or {}

        if data.get("status") not in (0, 1):
            return jsonify({"error": "Invalid status"}), 400

        result = d1_patch(
            f"/api/users/{user_id}/status",
            {"status": data["status"]}
        )

        return jsonify(result), 200

    except Exception as e:
        print(f"D1 update user status error: {e}")
        return jsonify({"error": "Unable to update user status"}), 502


@user_bp.route("/users/<int:user_id>", methods=["DELETE"])
def remove_user(user_id):
    try:
        result = d1_delete(f"/api/users/{user_id}")
        return jsonify(result), 200

    except Exception as e:
        print(f"D1 delete user error: {e}")
        return jsonify({"error": "Unable to delete user"}), 502


@user_bp.route("/users/bulk-delete", methods=["POST"])
def bulk_remove_users():
    try:
        data = request.get_json() or {}
        ids = data.get("ids", [])

        if not isinstance(ids, list):
            return jsonify({"error": "Invalid IDs"}), 400

        if any(type(user_id) is not int or user_id <= 0 for user_id in ids):
            return jsonify({"error": "Invalid IDs"}), 400

        result = d1_post(
            "/api/users/bulk-delete",
            {"ids": ids}
        )

        return jsonify(result), 200

    except Exception as e:
        print(f"D1 bulk delete users error: {e}")
        return jsonify({"error": "Unable to delete users"}), 502