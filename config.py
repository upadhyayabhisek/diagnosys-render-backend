import os
from dotenv import load_dotenv


load_dotenv()


WORKER_API_URL = os.getenv(
    "WORKER_API_URL",
    os.getenv(
        "D1_API_URL",
        "https://mediai-d1-api.g38099933.workers.dev"
    )
).rstrip("/")

D1_API_URL = WORKER_API_URL

D1_API_SECRET = os.getenv("D1_API_SECRET")


def get_d1_headers():
    if not D1_API_SECRET:
        raise RuntimeError(
            "D1_API_SECRET environment variable is missing"
        )

    return {
        "Authorization": f"Bearer {D1_API_SECRET}",
        "Content-Type": "application/json"
    }