import requests
from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from d1_client import d1_post, d1_get


auth_bp = Blueprint('auth', __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    try:
        data = request.get_json() or {}

        if not all(data.get(k) for k in ("name", "email", "password")):
            return jsonify({"error": "Missing required fields"}), 400

        name = data["name"]
        email = data["email"]
        password_hash = generate_password_hash(data["password"])
        role = "user"

        result = d1_post(
            "/api/users/register",
            {
                "name": name,
                "email": email,
                "password_hash": password_hash,
                "role": role,
                "gender": data.get("gender"),
                "birthday": data.get("birthday")
            }
        )

        return jsonify({
            "status": "success",
            "message": "User registered",
            "user": {
                "name": name,
                "email": email,
                "role": role
            }
        }), 201

    except requests.HTTPError as e:
        status = e.response.status_code

        if status == 409:
            return jsonify({"error": "Email already registered"}), 400

        if status == 400:
            return jsonify({"error": "Invalid registration details"}), 400

        print(f"D1 registration error: {e}")
        return jsonify({"error": "Unable to register user"}), 502

    except Exception as e:
        print(f"Registration error: {e}")
        return jsonify({"error": str(e)}), 500


@auth_bp.route("/login", methods=["POST"])
def login():
    try:
        data = request.get_json() or {}

        email = data.get("email")
        password = data.get("password")

        if not email or not password:
            return jsonify({
                "status": "error",
                "error": "Email and password are required"
            }), 400

        result = d1_get(
            "/api/users/by-email",
            params={"email": email}
        )

        user = result.get("user")

        if not user or not check_password_hash(
            user["password"], password
        ):
            return jsonify({
                "status": "error",
                "error": "Invalid email or password"
            }), 401

        if user["status"] != 1:
            return jsonify({
                "status": "error",
                "error": "account_disabled"
            }), 403

        return jsonify({
            "status": "success",
            "user": {
                "name": user["name"],
                "email": user["email"],
                "role": user["role"]
            }
        }), 200

    except requests.HTTPError as e:
        if e.response.status_code == 404:
            return jsonify({
                "status": "error",
                "error": "Invalid email or password"
            }), 401

        print(f"D1 login error: {e}")
        return jsonify({"error": "Unable to login"}), 502

    except Exception as e:
        print(f"Login error: {e}")
        return jsonify({"error": str(e)}), 500