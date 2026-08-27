from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse

from app.schemas import ScanRequest
from app.scanner.cookies import evaluate_cookie_security
from app.scanner.headers import evaluate_security_headers, server_header_status
from app.scanner.https import fetch_url
from app.scanner.scoring import compute_score, score_to_label
from app.security.url_validator import validate_and_normalize_url

APP_ROOT = Path(__file__).resolve().parent.parent
FRONTEND_DIR = APP_ROOT.parent / "frontend"

app = FastAPI(title="Website Security Checker", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_index() -> FileResponse:
    index_file = FRONTEND_DIR / "index.html"
    if not index_file.exists():
        return JSONResponse({"detail": "Frontend not found."}, status_code=500)
    return FileResponse(index_file)


@app.get("/styles.css")
def serve_css() -> FileResponse:
    css_file = FRONTEND_DIR / "styles.css"
    return FileResponse(css_file)


@app.get("/app.js")
def serve_js() -> FileResponse:
    js_file = FRONTEND_DIR / "app.js"
    return FileResponse(js_file)


@app.get("/api/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "website-security-checker"}


@app.post("/api/scan")
async def scan_website(payload: ScanRequest) -> dict[str, Any]:
    try:
        normalized_url = validate_and_normalize_url(payload.url)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    try:
        response = await fetch_url(normalized_url)
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=422, detail=f"Could not fetch the website: {exc}") from exc

    headers = response["headers"]
    lower_headers = {str(key).lower(): str(value) for key, value in headers.items()}
    status_code = int(response["status_code"])

    final_url = response["final_url"]
    parsed = urlsplit(final_url)
    scheme = parsed.scheme.lower()

    check_results = []

    https_pass = scheme == "https"
    check_results.append(
        {
            "id": "https",
            "label": "HTTPS",
            "status": "pass" if https_pass else "fail",
            "score": 20,
            "message": "The final site URL uses HTTPS." if https_pass else "The site is not using HTTPS.",
        }
    )

    original_scheme = urlsplit(payload.url.strip()).scheme.lower()
    if original_scheme == "http":
        redirect_failed = not (scheme == "https" and status_code in {200, 301, 302, 303, 307, 308})
        redirect_status = "pass" if scheme == "https" and response["history"] else "fail"
        redirect_message = "HTTP requests redirect to HTTPS." if redirect_status == "pass" else "HTTP requests are not redirecting to HTTPS."
        if not response["history"] and status_code == 200 and parsed.scheme == "http":
            redirect_status = "fail"
            redirect_message = "The site responds on HTTP without redirecting to HTTPS."
    else:
        redirect_status = "pass"
        redirect_message = "No HTTP-to-HTTPS redirect check is needed because the URL already uses HTTPS."
    check_results.append(
        {
            "id": "https_redirect",
            "label": "HTTPS Redirect",
            "status": redirect_status,
            "score": 10,
            "message": redirect_message,
        }
    )

    for header_check in evaluate_security_headers(lower_headers):
        header_check["score"] = {
            "strict_transport_security": 15,
            "content_security_policy": 15,
            "x_content_type_options": 10,
            "referrer_policy": 5,
            "permissions_policy": 5,
        }.get(header_check["id"], 0)
        check_results.append(header_check)

    check_results.append(server_header_status(lower_headers))
    check_results.append(evaluate_cookie_security(response["raw_headers"]))

    computed_score = compute_score(check_results)
    overall_status = score_to_label(computed_score)

    return {
        "url": normalized_url,
        "score": computed_score,
        "status": overall_status,
        "checks": check_results,
        "status_code": status_code,
        "response_time_ms": response["elapsed_ms"],
    }


@app.get("/api/test")
def test_endpoint() -> dict[str, str]:
    return {"status": "ok"}
