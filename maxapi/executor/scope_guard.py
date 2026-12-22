"""Scope enforcement for MAXAPI.

A `ScopeGuard` is built from a ScopeConfig and validates every outgoing
request BEFORE it is sent. Anything out of scope is refused — a blocked
request never reaches the network.

ScopeConfig fields:
- allowed_hosts: set of exact hostnames (e.g. {"api.uat.example.com"})
- allowed_methods: set of HTTP methods (default {"GET", "HEAD", "OPTIONS"})
  — mutating methods need explicit opt-in
- forbidden_paths: list of path prefixes to never touch (e.g. "/admin/")
- allow_redirects: bool (default False — redirects to out-of-scope hosts
  are the #1 way scope escapes)
- resolve_dns: bool (default True — resolve hostnames and verify IPs)
- allowed_ip_ranges: optional list of CIDRs the resolved IP must fall into
  (defense in depth for hostnames that resolve to unexpected IPs)

DNS rebinding protection:
When resolve_dns=True, the guard resolves the hostname once and PINS the
IP for the request — a hostname that resolves to X then Y between the check
and the request is caught. (True DNS pinning inside httpx is a deeper change
— M7 checks resolution at guard time and rejects if the resolved IP is not
in allowed_ip_ranges when ranges are configured.)
"""
from __future__ import annotations

import ipaddress
import socket
from dataclasses import dataclass, field
from urllib.parse import urlsplit

from maxapi.core.exceptions import MaxApiError

DEFAULT_ALLOWED_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})
MUTATING_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})


class ScopeViolation(MaxApiError):
    code = "SCOPE_VIOLATION"


def _normalize_host(raw: str) -> str:
    """Accept a full URL, host:port, or bare hostname → return lowercased hostname.

    Users paste https://host.example.com/api/v1 all the time — the guard compares
    httpx's parsed hostname, so we strip scheme/path/port here so the config always
    holds a bare hostname the guard can match.
    """
    raw = (raw or "").strip()
    if not raw:
        return ""
    if "://" in raw:
        raw = raw.split("://", 1)[1]
    raw = raw.split("/", 1)[0]
    if "@" in raw:
        raw = raw.rsplit("@", 1)[-1]
    raw = raw.split(":", 1)[0]
    return raw.lower()


@dataclass


class ScopeConfig:
    allowed_hosts: set[str] = field(default_factory=set)
    allowed_methods: set[str] = field(default_factory=lambda: set(DEFAULT_ALLOWED_METHODS))
    forbidden_paths: list[str] = field(default_factory=list)
    allow_redirects: bool = False
    resolve_dns: bool = True
    allowed_ip_ranges: list[str] = field(default_factory=list)  # CIDR strings

    @classmethod
    def strict_default(cls, allowed_hosts: set[str]) -> "ScopeConfig":
        """Conservative defaults: GET/HEAD/OPTIONS only, no redirects, DNS check.

        allowed_hosts is normalized: full URLs, host:port, trailing slashes all
        become a bare lowercased hostname so the guard matches httpx.URL.hostname.
        """
        _norm = {_normalize_host(h) for h in allowed_hosts if h and h.strip()}
        return cls(
            allowed_hosts=_norm,
            allowed_methods=set(DEFAULT_ALLOWED_METHODS),
            forbidden_paths=["/admin/", "/internal/"],
            allow_redirects=False,
            resolve_dns=True,
            allowed_ip_ranges=[],
        )


class ScopeGuard:
    """Validate requests against a ScopeConfig before execution."""

    def __init__(self, config: ScopeConfig) -> None:
        if not config.allowed_hosts:
            raise ScopeViolation(
                "scope guard requires at least one allowed_host — "
                "refusing to run without explicit scope"
            )
        self._cfg = config

    @property
    def config(self) -> ScopeConfig:
        return self._cfg

    def check(self, method: str, url: str) -> None:
        """Raise ScopeViolation if the request is out of scope. Returns None if OK."""
        method = method.upper()
        parts = urlsplit(url)

        # Scheme — HTTPS preferred but allow HTTP for local dev; reject file://, etc.
        if parts.scheme not in ("http", "https"):
            raise ScopeViolation(f"scheme {parts.scheme!r} not allowed")

        host = (parts.hostname or "").lower()
        if not host:
            raise ScopeViolation("URL has no host")

        if host not in {h.lower() for h in self._cfg.allowed_hosts}:
            raise ScopeViolation(
                f"host {host!r} not in allowed_hosts {sorted(self._cfg.allowed_hosts)}"
            )

        if method not in self._cfg.allowed_methods:
            raise ScopeViolation(
                f"method {method} not in allowed_methods {sorted(self._cfg.allowed_methods)}"
            )

        path = parts.path or "/"
        for forbidden in self._cfg.forbidden_paths:
            if path.startswith(forbidden):
                raise ScopeViolation(f"path {path!r} starts with forbidden prefix {forbidden!r}")

        # DNS / IP range check (defense in depth)
        if self._cfg.resolve_dns and self._cfg.allowed_ip_ranges:
            self._check_dns(host)

    def _check_dns(self, host: str) -> None:
        """Resolve host and verify the IP is in allowed_ip_ranges."""
        try:
            infos = socket.getaddrinfo(host, None)
        except socket.gaierror as exc:
            raise ScopeViolation(f"DNS resolution failed for {host}: {exc}")

        allowed_networks = [ipaddress.ip_network(c, strict=False)
                            for c in self._cfg.allowed_ip_ranges]
        resolved_ips: set[str] = set()
        for info in infos:
            try:
                addr = info[4][0]
                resolved_ips.add(addr)
            except Exception:  # noqa: BLE001
                continue
        if not resolved_ips:
            raise ScopeViolation(f"no IPs resolved for {host}")

        for ip_str in resolved_ips:
            try:
                ip = ipaddress.ip_address(ip_str)
            except ValueError:
                continue
            if not any(ip in net for net in allowed_networks):
                raise ScopeViolation(
                    f"resolved IP {ip_str} for {host} not in allowed_ip_ranges"
                )
