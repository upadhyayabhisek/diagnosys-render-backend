
import os
import requests
from flask import Blueprint, request, jsonify

doctor_bp = Blueprint('doctors', __name__)

D1_API_URL = os.getenv(
    "D1_API_URL",
    "https://mediai-d1-api.g38099933.workers.dev"
)

D1_API_SECRET = os.getenv("D1_API_SECRET")


def d1_request(endpoint, method="GET", data=None):
    if not D1_API_SECRET:
        raise RuntimeError("D1_API_SECRET environment variable is missing")

    response = requests.request(
        method,
        f"{D1_API_URL}{endpoint}",
        json=data,
        headers={
            "Authorization": f"Bearer {D1_API_SECRET}"
        },
        timeout=15
    )

    response.raise_for_status()

    if response.content:
        return response.json()

    return {}


@doctor_bp.route("/doctors", methods=["GET", "POST"])
def handle_doctors():
    try:
        if request.method == "GET":
            return jsonify(d1_request("/api/doctors")), 200

        data = request.get_json()

        result = d1_request(
            "/api/doctors",
            method="POST",
            data=data
        )

        return jsonify(result), 201

    except requests.RequestException as e:
        print(f"D1 doctor error: {e}")
        return jsonify({"error": "Unable to process doctor request"}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@doctor_bp.route("/doctors/<int:doc_id>", methods=["PUT", "DELETE"])
def modify_doctor(doc_id):
    try:
        if request.method == "PUT":
            data = request.get_json()

            result = d1_request(
                f"/api/doctors/{doc_id}",
                method="PUT",
                data=data
            )

            return jsonify(result), 200

        result = d1_request(
            f"/api/doctors/{doc_id}",
            method="DELETE"
        )

        return jsonify(result), 200

    except requests.RequestException as e:
        print(f"D1 doctor modification error: {e}")
        return jsonify({"error": "Unable to modify doctor"}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@doctor_bp.route("/doctors/bulk-delete", methods=["POST"])
def bulk_remove_doctors():
    try:
        data = request.get_json() or {}
        ids = data.get("ids", [])

        if not ids:
            return jsonify({
                "status": "error",
                "message": "No IDs provided"
            }), 400

        result = d1_request(
            "/api/doctors/bulk-delete",
            method="POST",
            data=data
        )

        return jsonify(result), 200

    except requests.RequestException as e:
        print(f"D1 doctor bulk deletion error: {e}")
        return jsonify({"error": "Unable to delete doctors"}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500
