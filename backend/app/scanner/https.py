from __future__ import annotations

import time
from typing import Any

import httpx


DEFAULT_HEADERS = {
    "User-Agent": "WebsiteSecurityChecker/1.0 (+educational security scanner)",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


async def fetch_url(url: str, *, timeout: float = 10.0, max_bytes: int = 1048576) -> dict[str, Any]:
    async with httpx.AsyncClient(
        headers=DEFAULT_HEADERS,
        follow_redirects=True,
        timeout=httpx.Timeout(timeout, connect=timeout, read=timeout),
        limits=httpx.Limits(max_keepalive_connections=5, max_connections=10),
    ) as client:
        start = time.perf_counter()
        async with client.stream("GET", url) as response:
            chunks = []
            total_read = 0
            async for chunk in response.aiter_bytes():
                if total_read + len(chunk) > max_bytes:
                    remaining = max_bytes - total_read
                    if remaining > 0:
                        chunks.append(chunk[:remaining])
                    break
                chunks.append(chunk)
                total_read += len(chunk)

            elapsed_ms = int((time.perf_counter() - start) * 1000)
            body = b"".join(chunks)
            return {
                "status_code": response.status_code,
                "final_url": str(response.url),
                "headers": dict(response.headers),
                "cookies": response.cookies,
                "elapsed_ms": elapsed_ms,
                "body_size": len(body),
                "history": list(response.history),
                "raw_headers": response.headers,
            }
