
import os
import requests
from flask import Blueprint, request, jsonify
from recommender_service import recommender

fitness_bp = Blueprint('fitness', __name__)

D1_API_URL = os.getenv(
    "D1_API_URL",
    "https://mediai-d1-api.g38099933.workers.dev"
)

D1_API_SECRET = os.getenv("D1_API_SECRET")


def d1_request(endpoint, method="GET", data=None, params=None):
    if not D1_API_SECRET:
        raise RuntimeError("D1_API_SECRET environment variable is missing")

    response = requests.request(
        method,
        f"{D1_API_URL}{endpoint}",
        json=data,
        params=params,
        headers={
            "Authorization": f"Bearer {D1_API_SECRET}"
        },
        timeout=15
    )

    response.raise_for_status()

    if response.content:
        return response.json()

    return {}


@fitness_bp.route("/save-workout", methods=["POST"])
def save_workout():
    try:
        data = request.get_json() or {}

        email = data.get("email")
        rec = data.get("recommendation")

        if not email or not rec:
            return jsonify({
                "status": "error",
                "message": "Missing info"
            }), 400

        result = d1_request(
            "/api/workouts",
            method="POST",
            data={
                "email": email,
                "target_muscle": rec["target"],
                "difficulty": data.get("difficulty"),
                "exercises": rec["exercises"],
                "total_calories": rec["expected_burn"]
            }
        )

        return jsonify(result), 200

    except requests.RequestException as e:
        print(f"D1 workout save error: {e}")
        return jsonify({
            "status": "error",
            "message": "Unable to save workout"
        }), 502

    except Exception as e:
        print(f"Workout save error: {e}")
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@fitness_bp.route("/recommend-workout", methods=["POST"])
def recommend_workout():
    if recommender is None:
        return jsonify({
            "error": "Recommender system is not initialized"
        }), 500

    data = request.get_json() or {}

    difficulty = data.get("difficulty", "Beginner")
    target_muscle = data.get("target_muscle", "Full Body")

    try:
        user_weight = float(data.get("weight", 70))
    except (ValueError, TypeError):
        user_weight = 70.0

    weight_multiplier = user_weight / 70.0

    try:
        recommendations_df = recommender.recommend(
            difficulty,
            target_muscle
        )

        exercises = []
        running_total = 0

        for _, row in recommendations_df.iterrows():
            base_calories = row["Calories_Burned"] / 100
            adjusted_calories = int(
                base_calories * weight_multiplier
            )

            exercises.append({
                "name": row["Name of Exercise"],
                "sets": "3 Sets x 12 Reps",
                "calories": adjusted_calories
            })

            running_total += adjusted_calories

        return jsonify({
            "target": target_muscle,
            "exercises": exercises,
            "expected_burn": running_total
        })

    except Exception as e:
        print(f"Recommendation Error: {e}")
        return jsonify({"error": str(e)}), 500


@fitness_bp.route("/get-workout-plan", methods=["GET"])
def get_workout_plan():
    email = request.args.get("email")

    if not email:
        return jsonify({
            "error": "Email is required"
        }), 400

    try:
        workout_data = d1_request(
            "/api/workouts",
            params={"email": email}
        )

        return jsonify(workout_data), 200

    except requests.RequestException as e:
        print(f"D1 workout fetch error: {e}")
        return jsonify({
            "error": "Unable to fetch workout plan"
        }), 502

    except Exception as e:
        print(f"Workout fetch error: {e}")
        return jsonify({"error": str(e)}), 500
