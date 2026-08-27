from __future__ import annotations

from typing import Any


REQUIRED_HEADERS = [
    "strict-transport-security",
    "content-security-policy",
    "x-content-type-options",
    "referrer-policy",
    "permissions-policy",
]


def evaluate_security_headers(headers: dict[str, Any]) -> list[dict[str, Any]]:
    checks = []
    for header_name in REQUIRED_HEADERS:
        present = header_name in {name.lower(): value for name, value in headers.items()}
        checks.append(
            {
                "id": header_name.replace("-", "_"),
                "label": header_name.replace("-", " ").title(),
                "status": "pass" if present else "fail",
                "message": f"{header_name.upper()} is present." if present else f"Missing {header_name.upper()} header."
            }
        )
    return checks


def server_header_status(headers: dict[str, Any]) -> dict[str, Any]:
    server_value = headers.get("server") or headers.get("Server")
    if not server_value:
        return {
            "id": "server_information",
            "label": "Server Information Protection",
            "status": "pass",
            "message": "Server header is not exposing technology details.",
            "score": 10,
        }

    if any(token.isdigit() for token in str(server_value).split()) or "/" in str(server_value):
        return {
            "id": "server_information",
            "label": "Server Information Protection",
            "status": "fail",
            "message": "Server header appears to expose technology or version details.",
            "score": 0,
        }

    return {
        "id": "server_information",
        "label": "Server Information Protection",
        "status": "warning",
        "message": "Server header is present but does not clearly expose a version.",
        "score": 5,
    }
