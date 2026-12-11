import os
import requests
from flask import Blueprint, request, jsonify

reports_bp = Blueprint('reports_bp', __name__)

D1_API_URL = os.getenv(
    "D1_API_URL",
    "https://mediai-d1-api.g38099933.workers.dev"
)

D1_API_SECRET = os.getenv("D1_API_SECRET")

DISEASE_TABLES = {
    "Diabetes": {"prefix": "DIA"},
    "Kidney": {"prefix": "KID"},
    "Liver": {"prefix": "LIV"}
}


def d1_request(endpoint, params=None):
    if not D1_API_SECRET:
        raise RuntimeError("D1_API_SECRET environment variable is missing")

    response = requests.get(
        f"{D1_API_URL}{endpoint}",
        params=params,
        headers={
            "Authorization": f"Bearer {D1_API_SECRET}"
        },
        timeout=15
    )

    response.raise_for_status()
    return response.json()


# =====================================================
# GET ALL REPORTS
# =====================================================

@reports_bp.route('/api/reports/<user_email>', methods=['GET'])
def get_user_reports(user_email):

    try:
        page = max(1, int(request.args.get('page', 1)))
        limit = max(1, min(100, int(request.args.get('limit', 5))))

        data = d1_request(
            f"/api/reports/{requests.utils.quote(user_email, safe='')}",
            params={
                "page": page,
                "limit": limit
            }
        )

        return jsonify(data), 200

    except requests.RequestException as e:
        print(f"D1 reports error: {e}")
        return jsonify({"error": "Unable to fetch reports"}), 502

    except Exception as e:
        print(f"Error fetching reports: {e}")
        return jsonify({"error": str(e)}), 500


# =====================================================
# GET SINGLE REPORT DETAILS
# =====================================================

@reports_bp.route('/api/report-details/<report_code>', methods=['GET'])
def get_report_details(report_code):

    try:
        data = d1_request(
            f"/api/report-details/{requests.utils.quote(report_code, safe='')}"
        )

        return jsonify(data), 200

    except requests.HTTPError as e:
        status = e.response.status_code

        if status == 404:
            return jsonify({"error": "Report not found"}), 404

        if status == 400:
            return jsonify({"error": "Invalid report code"}), 400

        print(f"D1 report details error: {e}")
        return jsonify({"error": "Unable to fetch report"}), 502

    except Exception as e:
        print(f"Report details error: {e}")
        return jsonify({"error": str(e)}), 500


# =====================================================
# DISEASE TRENDS
# =====================================================

@reports_bp.route(
    '/api/trends/<disease_type>/<user_email>',
    methods=['GET']
)
def get_disease_trends(disease_type, user_email):

    try:
        disease_type = disease_type.capitalize()

        if disease_type not in DISEASE_TABLES:
            return jsonify({
                "error": "Unsupported disease type"
            }), 400

        data = d1_request(
            f"/api/trends/{disease_type}/{requests.utils.quote(user_email, safe='')}"
        )

        return jsonify(data), 200

    except requests.HTTPError as e:
        print(f"D1 trends error: {e}")
        return jsonify({"error": "Unable to fetch trends"}), 502

    except Exception as e:
        print(f"Trends error: {e}")
        return jsonify({"error": str(e)}), 500
