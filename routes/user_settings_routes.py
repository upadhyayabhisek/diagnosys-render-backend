from flask import Blueprint, request, jsonify
from d1_client import d1_get, d1_put

user_settings_bp = Blueprint("user_settings_bp", __name__)


@user_settings_bp.route("/api/user/settings/<email>", methods=["GET"])
def get_user_settings(email):
    try:
        result = d1_get(
            "/api/user/settings",
            params={"email": email}
        )

        return jsonify({
            "user": result.get("user"),
            "profile": result.get("profile")
        }), 200

    except Exception as e:
        status_code = getattr(
            getattr(e, "response", None),
            "status_code",
            500
        )

        return jsonify({"error": str(e)}), status_code


@user_settings_bp.route("/api/user/settings/<email>", methods=["PUT"])
def update_user_settings(email):
    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Invalid request body"}), 400

        result = d1_put(
            "/api/user/settings",
            data,
            params={"email": email}
        )

        return jsonify({
            "message": "Profile updated successfully"
        }), 200

    except Exception as e:
        status_code = getattr(
            getattr(e, "response", None),
            "status_code",
            500
        )

        return jsonify({"error": str(e)}), status_code
