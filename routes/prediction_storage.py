
from d1_client import d1_post


def save_prediction(
    disease_type,
    user_email,
    inputs,
    result,
    confidence
):
    response = d1_post(
        "/api/predictions",
        {
            "disease_type": disease_type,
            "user_email": user_email or "Guest",
            "inputs": inputs,
            "result": result,
            "confidence": float(confidence)
        }
    )

    if response.get("status") != "success":
        raise RuntimeError("Failed to save prediction to D1")

    return response["report_id"]
