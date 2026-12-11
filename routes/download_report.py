
import os
import requests
import json
from io import BytesIO

from flask import Blueprint, send_file, abort, current_app
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors

report_bp = Blueprint('reports', __name__)

D1_API_URL = os.getenv(
    "D1_API_URL",
    "https://mediai-d1-api.g38099933.workers.dev"
)

D1_API_SECRET = os.getenv("D1_API_SECRET")


def get_report_data(report_id):

    if not D1_API_SECRET:
        raise RuntimeError(
            "D1_API_SECRET environment variable is missing"
        )

    response = requests.get(
        f"{D1_API_URL}/api/download-report/{report_id}",
        headers={
            "Authorization": f"Bearer {D1_API_SECRET}"
        },
        timeout=15
    )

    response.raise_for_status()

    return response.json()


@report_bp.route('/download_report/<int:report_id>')
def download_report(report_id):

    try:
        data = get_report_data(report_id)

        report_meta = data["report"]
        details = data["details"]

        input_data = json.loads(
            details["inputs_json"]
        )

        disease_type = report_meta["disease_type"]

        buffer = BytesIO()

        p = canvas.Canvas(buffer, pagesize=letter)

        width, height = letter
        y = height - 60

        try:
            logo_path = os.path.join(
                current_app.static_folder,
                'images',
                'diagn-sys-high-resolution-logo.png'
            )
        except Exception as e:
            print(f"Logo print error: {e}")

        y -= 80

        p.setFont("Helvetica-Bold", 20)
        p.drawCentredString(
            width / 2,
            y,
            "Clinical Analysis Report"
        )

        y -= 50

        p.setFont("Helvetica-Bold", 14)
        p.drawString(50, y, "Patient Information")

        y -= 5
        p.line(50, y, width - 50, y)

        y -= 25

        p.setFont("Helvetica", 11)

        info_lines = [
            ("Name", report_meta['name']),
            ("Email", report_meta['email']),
            ("Gender", report_meta['gender'] or "N/A"),
            ("Date", report_meta['created_at'])
        ]

        for label, val in info_lines:

            p.setFont("Helvetica-Bold", 10)
            p.drawString(60, y, f"{label}:")

            p.setFont("Helvetica", 10)
            p.drawString(150, y, str(val))

            y -= 18

        y -= 15

        p.setFont("Helvetica-Bold", 14)
        p.drawString(50, y, "AI Diagnosis Summary")

        y -= 5
        p.line(50, y, width - 50, y)

        y -= 25

        p.setFont("Helvetica-Bold", 11)
        p.drawString(60, y, "Disease Type:")

        p.setFont("Helvetica", 11)
        p.drawString(
            150,
            y,
            f"{disease_type} Analysis"
        )

        y -= 20

        res_text = str(details['result'])

        if any(
            word in res_text.lower()
            for word in ['positive', 'detected', 'ckd', 'disease']
        ):
            p.setFillColor(colors.red)
        else:
            p.setFillColor(colors.forestgreen)

        p.setFont("Helvetica-Bold", 12)
        p.drawString(60, y, "Final Result:")
        p.drawString(150, y, res_text.upper())

        p.setFillColor(colors.black)

        y -= 20

        p.setFont("Helvetica-Bold", 11)
        p.drawString(60, y, "Confidence:")

        p.setFont("Helvetica", 11)
        p.drawString(
            150,
            y,
            f"{details['confidence']}%"
        )

        y -= 30

        p.setFont("Helvetica-Bold", 14)
        p.drawString(50, y, "Analyzed Bio-Markers")

        y -= 5
        p.line(50, y, width - 50, y)

        y -= 20

        p.setFont("Helvetica", 10)

        for key, value in input_data.items():

            clean_key = key.replace('_', ' ').title()

            p.drawString(
                60,
                y,
                f"• {clean_key}:"
            )

            p.drawRightString(
                width - 70,
                y,
                str(value)
            )

            y -= 16

            if y < 80:
                p.showPage()
                y = height - 60
                p.setFont("Helvetica", 10)

        p.setFont("Helvetica-Oblique", 8)
        p.setFillColor(colors.grey)

        p.drawCentredString(
            width / 2,
            40,
            "Disclaimer: This AI-generated report is for informational purposes only."
        )

        p.drawCentredString(
            width / 2,
            30,
            "Please consult a medical professional for official diagnosis."
        )

        p.showPage()
        p.save()

        buffer.seek(0)

        return send_file(
            buffer,
            as_attachment=True,
            download_name=f"Report_{disease_type}_{report_id}.pdf",
            mimetype='application/pdf'
        )

    except requests.HTTPError as e:

        status = e.response.status_code

        if status == 404:
            abort(404, description="Report record not found.")

        if status == 400:
            abort(400, description="Invalid disease type.")

        print(f"D1 PDF error: {e}")
        abort(502)

    except Exception as e:

        print(f"PDF Error: {str(e)}")
        abort(500)
