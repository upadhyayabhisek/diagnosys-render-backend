
import os
from flask import Flask, jsonify
from flask_cors import CORS

from routes.auth_routes import auth_bp
from routes.chatbot_routes import chatbot_bp
from routes.user_routes import user_bp
from routes.faq_routes import faq_bp
from routes.hospital_routes import hospital_bp
from routes.doctor_routes import doctor_bp
from routes.fitness_routes import fitness_bp
from routes.diabetes_routes import diabetes_bp
from routes.liver_routes import liver_bp
from routes.kidney_routes import kidney_bp
from routes.report_routes import reports_bp
from routes.admin_dashboard import admin_dashboard_bp
from routes.user_settings_routes import user_settings_bp
from routes.download_report import report_bp


app = Flask(__name__)

frontend_origins = os.getenv(
    "FRONTEND_ORIGIN",
    "https://diagnosys.abhisekupadhyay.com.np"
).split(",")

CORS(
    app,
    resources={
        r"/*": {
            "origins": [origin.strip() for origin in frontend_origins]
        }
    }
)

# Register existing routes
blueprints = [
    auth_bp,
    chatbot_bp,
    user_bp,
    faq_bp,
    hospital_bp,
    doctor_bp,
    fitness_bp,
    diabetes_bp,
    liver_bp,
    kidney_bp,
    reports_bp,
    admin_dashboard_bp,
    user_settings_bp,
    report_bp,
]

for blueprint in blueprints:
    app.register_blueprint(blueprint)


@app.route("/")
def home():
    return jsonify({
        "message": "Diagnosys Backend running",
        "status": "healthy"
    })


@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "service": "diagnosys-python-backend"
    }), 200


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5001)),
        debug=False
    )
