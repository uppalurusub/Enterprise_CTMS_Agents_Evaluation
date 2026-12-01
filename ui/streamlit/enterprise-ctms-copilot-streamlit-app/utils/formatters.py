import uuid
from typing import Any


PRIMARY_RESPONSE_FIELDS = (
    "answer",
    "response",
    "message",
    "result",
)


def generate_session() -> str:
    return str(uuid.uuid4())


def extract_primary_response(response: dict) -> Any | None:
    for field in PRIMARY_RESPONSE_FIELDS:
        if field in response:
            return response[field]

    return None
