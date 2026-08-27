from __future__ import annotations

from http.cookies import SimpleCookie
from typing import Any


def evaluate_cookie_security(raw_headers: Any) -> dict[str, Any]:
    cookie_strings = raw_headers.get_list("set-cookie") if hasattr(raw_headers, "get_list") else []
    if not cookie_strings:
        return {
            "id": "cookies",
            "label": "Cookie Security",
            "status": "pass",
            "message": "No cookies were set by the server.",
            "score": 10,
        }

    issues: list[str] = []
    seen = 0
    for cookie_header in cookie_strings:
        cookie = SimpleCookie()
        cookie.load(cookie_header)
        for morsel in cookie.values():
            seen += 1
            missing = []
            if not morsel['secure']:
                missing.append('Secure')
            if not morsel['httponly']:
                missing.append('HttpOnly')
            if morsel['samesite'].lower() not in {"lax", "strict", "none"}:
                missing.append('SameSite')
            if missing:
                issues.append(f"Cookie '{morsel.key}' is missing: {', '.join(missing)}")

    if not issues:
        return {
            "id": "cookies",
            "label": "Cookie Security",
            "status": "pass",
            "message": "All observed cookies include the recommended security attributes.",
            "score": 10,
        }
    if len(issues) >= seen:
        return {
            "id": "cookies",
            "label": "Cookie Security",
            "status": "fail",
            "message": "; ".join(issues[:3]),
            "score": 0,
        }
    return {
        "id": "cookies",
        "label": "Cookie Security",
        "status": "warning",
        "message": "; ".join(issues[:3]),
        "score": 5,
    }
