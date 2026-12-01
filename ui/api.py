import requests

from config import (
    CHAT_ENDPOINT    
)

def ask_ctms(payload):

    r = requests.post(
        CHAT_ENDPOINT,
        json=payload,
        timeout=300
    )

    r.raise_for_status()

    return r.json()