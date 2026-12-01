import requests

from config import CHAT_ENDPOINT


def ask_ctms(payload: dict) -> dict:
    response = requests.post(
        CHAT_ENDPOINT,
        json=payload,
        timeout=300,
    )
    response.raise_for_status()
    return response.json()
