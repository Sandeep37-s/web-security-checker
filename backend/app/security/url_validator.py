import ipaddress
import socket
from typing import Iterable
from urllib.parse import urlsplit, urlunsplit


ALLOWED_SCHEMES = {"http", "https"}


def _is_blocked_ip(ip: ipaddress._BaseAddress) -> bool:
    return (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_reserved
        or ip.is_multicast
        or ip.is_unspecified
    )


def _resolve_hostname(hostname: str) -> set[ipaddress._BaseAddress]:
    try:
        infos = socket.getaddrinfo(hostname, None, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:  # pragma: no cover - network errors are validated live
        raise ValueError(f"Could not resolve hostname: {hostname}") from exc

    resolved = set()
    for info in infos:
        address = info[4][0]
        try:
            resolved.add(ipaddress.ip_address(address))
        except ValueError:
            continue
    return resolved


def validate_and_normalize_url(raw_url: str) -> str:
    if raw_url is None or not str(raw_url).strip():
        raise ValueError("A website URL is required.")

    candidate = str(raw_url).strip()
    if any(ch.isspace() for ch in candidate):
        raise ValueError("URL cannot contain spaces.")

    if "::" in candidate:
        raise ValueError("Invalid URL format.")

    parsed = urlsplit(candidate)
    if not parsed.scheme:
        candidate = "https://" + candidate
        parsed = urlsplit(candidate)

    scheme = parsed.scheme.lower()
    if scheme not in ALLOWED_SCHEMES:
        raise ValueError("Only http and https URLs are allowed.")

    if not parsed.netloc:
        raise ValueError("Please provide a valid URL with a hostname.")

    hostname = parsed.hostname
    if hostname is None:
        raise ValueError("Please provide a valid hostname.")

    hostname = hostname.lower()
    if hostname == "localhost" or hostname.endswith(".localhost"):
        raise ValueError("Localhost addresses are not allowed.")

    if hostname.startswith("["):
        hostname = hostname.strip("[]")

    try:
        ip = ipaddress.ip_address(hostname)
        if _is_blocked_ip(ip):
            raise ValueError("Private and local IP addresses are not allowed.")
    except ValueError:
        resolved_ips = _resolve_hostname(hostname)
        if not resolved_ips:
            raise ValueError("Could not resolve the hostname to a public IP address.")
        if any(_is_blocked_ip(ip) for ip in resolved_ips):
            raise ValueError("Private, loopback, and local addresses are not allowed.")

    clean_netloc = parsed.netloc
    if parsed.username or parsed.password:
        clean_netloc = parsed.hostname or hostname
        if parsed.port is not None:
            clean_netloc = f"{clean_netloc}:{parsed.port}"

    normalized = urlunsplit(
        (
            scheme,
            clean_netloc,
            parsed.path or "/",
            parsed.query,
            parsed.fragment,
        )
    )
    return normalized


def has_private_or_internal_hostname(hostname: str) -> bool:
    try:
        ip = ipaddress.ip_address(hostname)
        return _is_blocked_ip(ip)
    except ValueError:
        try:
            resolved_ips = _resolve_hostname(hostname)
        except ValueError:
            return True
        return any(_is_blocked_ip(ip) for ip in resolved_ips)
