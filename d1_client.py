
import requests
from config import D1_API_URL, get_d1_headers


def d1_get(path, params=None):
    response = requests.get(
        f"{D1_API_URL}{path}",
        headers=get_d1_headers(),
        params=params,
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def d1_post(path, data):
    response = requests.post(
        f"{D1_API_URL}{path}",
        headers=get_d1_headers(),
        json=data,
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def d1_patch(path, data):
    response = requests.patch(
        f"{D1_API_URL}{path}",
        headers=get_d1_headers(),
        json=data,
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def d1_delete(path):
    response = requests.delete(
        f"{D1_API_URL}{path}",
        headers=get_d1_headers(),
        timeout=15
    )
    response.raise_for_status()
    return response.json()

def d1_put(path, data, params=None):
    response = requests.put(
        f"{D1_API_URL}{path}",
        headers=get_d1_headers(),
        params=params,
        json=data,
        timeout=15
    )
    response.raise_for_status()
    return response.json()