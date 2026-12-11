
import os
import requests
from flask import Blueprint, request, jsonify

hospital_bp = Blueprint('hospitals', __name__)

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


@hospital_bp.route("/hospitals", methods=["GET"])
def fetch_hospitals():
    try:
        return jsonify(d1_request("/api/hospitals")), 200
    except requests.RequestException as e:
        print(f"D1 hospital fetch error: {e}")
        return jsonify({"error": "Unable to fetch hospitals"}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@hospital_bp.route("/hospitals", methods=["POST"])
def create_hospital():
    try:
        data = request.get_json()

        result = d1_request(
            "/api/hospitals",
            method="POST",
            data=data
        )

        return jsonify(result), 201

    except requests.RequestException as e:
        print(f"D1 hospital creation error: {e}")
        return jsonify({"error": "Unable to create hospital"}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@hospital_bp.route("/hospitals/<int:h_id>", methods=["PUT"])
def edit_hospital(h_id):
    try:
        data = request.get_json()

        result = d1_request(
            f"/api/hospitals/{h_id}",
            method="PUT",
            data=data
        )

        return jsonify(result), 200

    except requests.RequestException as e:
        print(f"D1 hospital update error: {e}")
        return jsonify({"error": "Unable to update hospital"}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@hospital_bp.route("/hospitals/<int:h_id>", methods=["DELETE"])
def remove_hospital(h_id):
    try:
        result = d1_request(
            f"/api/hospitals/{h_id}",
            method="DELETE"
        )

        return jsonify(result), 200

    except requests.RequestException as e:
        print(f"D1 hospital deletion error: {e}")
        return jsonify({"error": "Unable to delete hospital"}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@hospital_bp.route("/hospitals/bulk-delete", methods=["POST"])
def bulk_remove_hospitals():
    try:
        data = request.get_json()

        result = d1_request(
            "/api/hospitals/bulk-delete",
            method="POST",
            data=data
        )

        return jsonify(result), 200

    except requests.RequestException as e:
        print(f"D1 hospital bulk deletion error: {e}")
        return jsonify({"error": "Unable to delete hospitals"}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500
