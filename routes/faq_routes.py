
import os
import requests
from flask import Blueprint, request, jsonify

faq_bp = Blueprint('faqs', __name__)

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


@faq_bp.route("/faqs", methods=["GET"])
def fetch_faqs():
    try:
        return jsonify(d1_request("/api/faqs")), 200
    except requests.RequestException as e:
        print(f"D1 FAQ fetch error: {e}")
        return jsonify({"error": "Unable to fetch FAQs"}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@faq_bp.route("/api/faqs/active", methods=["GET"])
def fetch_public_faqs():
    try:
        return jsonify(d1_request("/api/faqs/active")), 200
    except requests.RequestException as e:
        print(f"D1 active FAQ error: {e}")
        return jsonify({"error": "Unable to fetch FAQs"}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@faq_bp.route("/faqs", methods=["POST"])
def create_faq():
    try:
        data = request.get_json()

        result = d1_request(
            "/api/faqs",
            method="POST",
            data=data
        )

        return jsonify(result), 201

    except requests.RequestException as e:
        print(f"D1 FAQ creation error: {e}")
        return jsonify({"error": "Unable to create FAQ"}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@faq_bp.route("/faqs/<int:faq_id>/status", methods=["PATCH"])
def toggle_faq(faq_id):
    try:
        data = request.get_json()

        result = d1_request(
            f"/api/faqs/{faq_id}/status",
            method="PATCH",
            data=data
        )

        return jsonify(result), 200

    except requests.RequestException as e:
        print(f"D1 FAQ status error: {e}")
        return jsonify({"error": "Unable to update FAQ status"}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@faq_bp.route("/faqs/<int:faq_id>", methods=["PUT"])
def update_faq(faq_id):
    try:
        data = request.get_json()

        result = d1_request(
            f"/api/faqs/{faq_id}",
            method="PUT",
            data=data
        )

        return jsonify(result), 200

    except requests.RequestException as e:
        print(f"D1 FAQ update error: {e}")
        return jsonify({"error": "Unable to update FAQ"}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@faq_bp.route("/faqs/<int:faq_id>", methods=["DELETE"])
def remove_faq(faq_id):
    try:
        result = d1_request(
            f"/api/faqs/{faq_id}",
            method="DELETE"
        )

        return jsonify(result), 200

    except requests.RequestException as e:
        print(f"D1 FAQ deletion error: {e}")
        return jsonify({"error": "Unable to delete FAQ"}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@faq_bp.route("/faqs/bulk-delete", methods=["POST"])
def bulk_remove_faqs():
    try:
        data = request.get_json()

        result = d1_request(
            "/api/faqs/bulk-delete",
            method="POST",
            data=data
        )

        return jsonify(result), 200

    except requests.RequestException as e:
        print(f"D1 FAQ bulk deletion error: {e}")
        return jsonify({"error": "Unable to delete FAQs"}), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500
