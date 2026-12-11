
import os
import requests

from flask import Blueprint, jsonify

admin_dashboard_bp = Blueprint(
    "admin_dashboard_bp",
    __name__
)

D1_API_URL = os.getenv(
    "D1_API_URL",
    "https://mediai-d1-api.g38099933.workers.dev"
)

D1_API_SECRET = os.getenv("D1_API_SECRET")


def d1_request(endpoint):

    if not D1_API_SECRET:
        raise RuntimeError(
            "D1_API_SECRET environment variable is missing"
        )

    response = requests.get(
        f"{D1_API_URL}{endpoint}",
        headers={
            "Authorization": f"Bearer {D1_API_SECRET}"
        },
        timeout=20
    )

    response.raise_for_status()

    return response.json()


# ---------------- ADMIN DASHBOARD ----------------

@admin_dashboard_bp.route(
    "/api/admin/dashboard",
    methods=["GET"]
)
def get_admin_dashboard():

    try:

        data = d1_request("/api/admin/dashboard")

        activity = []

        for user in data.get("users", []):

            activity.append({
                "type": "user_registered",
                "title": "New User Registered",
                "subtitle": user["email"],
                "time": user["created_at"],
                "icon": "lucide:user-plus",
                "color": "text-blue-500"
            })

        for prediction in data.get("predictions", []):

            activity.append({
                "type": "prediction",
                "title": f"{prediction['disease_type']} Prediction",
                "subtitle": prediction["user_email"],
                "time": prediction["created_at"],
                "icon": "lucide:brain-circuit",
                "color": "text-emerald-500"
            })

        activity.sort(
            key=lambda x: x["time"] or "",
            reverse=True
        )

        return jsonify({
            "metrics": data["metrics"],
            "activity": activity[:8]
        }), 200

    except requests.RequestException as e:

        print(f"D1 dashboard error: {e}")

        return jsonify({
            "error": "Unable to fetch dashboard data"
        }), 502

    except Exception as e:

        print(f"Dashboard error: {e}")

        return jsonify({
            "error": str(e)
        }), 500


# ---------------- SYSTEM ANALYTICS ----------------

@admin_dashboard_bp.route(
    "/api/admin/system-analytics",
    methods=["GET"]
)
def get_system_analytics():

    try:

        data = d1_request(
            "/api/admin/system-analytics"
        )

        predictions = data.get("predictions", [])

        total_predictions = len(predictions)

        diabetes_count = 0
        kidney_count = 0
        liver_count = 0

        confidence_sum = 0
        confidence_count = 0

        activity_map = {}
        recent_confidence = []

        for p in predictions:

            disease = p["disease_type"]
            date = p["created_at"]

            if disease == "Diabetes":
                diabetes_count += 1

            elif disease == "Kidney":
                kidney_count += 1

            elif disease == "Liver":
                liver_count += 1

            else:
                continue

            conf = p.get("confidence")

            if conf is not None:

                conf = float(conf)

                confidence_sum += conf
                confidence_count += 1

                recent_confidence.append(conf)

            day = str(date).split(" ")[0]

            activity_map[day] = (
                activity_map.get(day, 0) + 1
            )

        avg_confidence = (
            confidence_sum / confidence_count
            if confidence_count else 0
        )

        activity = [
            {"date": k, "count": v}
            for k, v in activity_map.items()
        ]

        activity.sort(
            key=lambda x: x["date"]
        )

        return jsonify({

            "stats": {
                "total_predictions": total_predictions,
                "diabetes": diabetes_count,
                "kidney": kidney_count,
                "liver": liver_count,
                "avg_confidence": round(
                    avg_confidence, 2
                )
            },

            "charts": {

                "disease_distribution": {
                    "labels": [
                        "Diabetes",
                        "Kidney",
                        "Liver"
                    ],
                    "data": [
                        diabetes_count,
                        kidney_count,
                        liver_count
                    ]
                },

                "confidence_trend": recent_confidence[:6],

                "activity": activity
            }

        }), 200

    except requests.RequestException as e:

        print(f"D1 analytics error: {e}")

        return jsonify({
            "error": "Unable to fetch system analytics"
        }), 502

    except Exception as e:

        print(f"System analytics error: {e}")

        return jsonify({
            "error": str(e)
        }), 500
