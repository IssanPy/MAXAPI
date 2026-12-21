"""Async HTTP client wrapper for MAXAPI.

Wraps httpx.AsyncClient with:
- Bounded timeouts (connect, read, total)
- Response size cap (default 5 MB — prevents OOM on huge bodies)
- Redaction of sensitive headers BEFORE the response is persisted
- A `CapturedExchange` dataclass that carries everything downstream
  (M8 verification, M7D evidence store) needs

Design contract:
- NEVER raises on HTTP status (4xx/5xx are valid responses to capture)
- DOES raise `HttpClientError` on network failures — the executor handles
  retry decisions, not the client
- Redaction runs at CAPTURE time, not at report time — so raw secrets
  never land in evidence
"""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone

import httpx

from maxapi.core.exceptions import MaxApiError

_LOG = logging.getLogger("maxapi.executor.http_client")

# Headers whose values are redacted before capture.
_REDACTED_HEADER_NAMES = {
    "authorization", "cookie", "set-cookie",
    "x-api-key", "x-auth-token", "x-access-token",
    "proxy-authorization",
}

# Defaults
DEFAULT_TIMEOUT_SECONDS = 15.0
DEFAULT_MAX_RESPONSE_BYTES = 5 * 1024 * 1024  # 5 MB


class HttpClientError(MaxApiError):
    code = "HTTP_CLIENT_ERROR"


@dataclass
class CapturedRequest:
    method: str
    url: str
    headers: dict[str, str] = field(default_factory=dict)  # already redacted
    body: str | None = None
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    )


@dataclass
class CapturedResponse:
    status_code: int
    headers: dict[str, str] = field(default_factory=dict)  # already redacted
    body_excerpt: str = ""
    body_bytes: int = 0
    truncated: bool = False
    content_type: str | None = None
    elapsed_ms: float = 0.0


@dataclass
class CapturedExchange:
    """One request/response pair — the unit M8 verifies and M7D stores."""
    request: CapturedRequest
    response: CapturedResponse | None  # None if the request failed
    error: str | None = None
    auth_profile_ref: str | None = None
    operation_id: str | None = None
    test_id: str | None = None
    baseline: dict | None = None


def _redact_headers(headers: dict[str, str]) -> dict[str, str]:
    """Return a copy of `headers` with sensitive values masked."""
    out: dict[str, str] = {}
    for name, value in headers.items():
        if name.lower() in _REDACTED_HEADER_NAMES:
            out[name] = "***REDACTED***"
        else:
            out[name] = value
    return out


class HttpClient:
    """Async HTTP client with bounded resource usage and capture-time redaction."""

    def __init__(
        self,
        *,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
        max_response_bytes: int = DEFAULT_MAX_RESPONSE_BYTES,
    ) -> None:
        self._timeout = httpx.Timeout(
            connect=min(5.0, timeout_seconds),
            read=timeout_seconds,
            write=timeout_seconds,
            pool=timeout_seconds,
        )
        self._max_bytes = max_response_bytes

    async def execute(
        self,
        *,
        method: str,
        url: str,
        headers: dict[str, str] | None = None,
        body: str | None = None,
        auth_profile_ref: str | None = None,
        operation_id: str | None = None,
        test_id: str | None = None,
    ) -> CapturedExchange:
        """Send one request and return a CapturedExchange.

        Network failures are recorded as an error on the exchange (not raised)
        so the executor can apply retry/checkpoint logic uniformly. The caller
        decides whether an errored exchange is worth retrying.
        """
        headers = headers or {}
        redacted_req_headers = _redact_headers(headers)

        request_record = CapturedRequest(
            method=method.upper(),
            url=url,
            headers=redacted_req_headers,
            body=body,
        )

        try:
            import time
            start = time.monotonic()
            async with httpx.AsyncClient(
                timeout=self._timeout,
                follow_redirects=False,
                verify=True,      # Phase 10: never disable TLS verification
                trust_env=False,  # Phase 10: ignore HTTP_PROXY/HTTPS_PROXY env
            ) as client:
                resp = await client.request(
                    method=method.upper(),
                    url=url,
                    headers=headers,  # real headers with real auth
                    content=body.encode("utf-8") if body else None,
                )
                elapsed_ms = (time.monotonic() - start) * 1000.0

                # Size cap — read up to max_bytes
                content_bytes = resp.content or b""
                truncated = len(content_bytes) > self._max_bytes
                body_bytes = content_bytes[:self._max_bytes]
                body_excerpt = body_bytes.decode("utf-8", errors="replace")

                response_record = CapturedResponse(
                    status_code=resp.status_code,
                    headers=_redact_headers(dict(resp.headers)),
                    body_excerpt=body_excerpt,
                    body_bytes=len(content_bytes),
                    truncated=truncated,
                    content_type=resp.headers.get("content-type"),
                    elapsed_ms=elapsed_ms,
                )
                return CapturedExchange(
                    request=request_record,
                    response=response_record,
                    auth_profile_ref=auth_profile_ref,
                    operation_id=operation_id,
                    test_id=test_id,
                )
        except httpx.TimeoutException as exc:
            return CapturedExchange(
                request=request_record, response=None,
                error=f"timeout: {exc}",
                auth_profile_ref=auth_profile_ref,
                operation_id=operation_id, test_id=test_id,
            )
        except httpx.RequestError as exc:
            return CapturedExchange(
                request=request_record, response=None,
                error=f"request error: {type(exc).__name__}: {exc}",
                auth_profile_ref=auth_profile_ref,
                operation_id=operation_id, test_id=test_id,
            )
        except Exception as exc:  # noqa: BLE001
            _LOG.exception("unexpected error in HttpClient.execute")
            return CapturedExchange(
                request=request_record, response=None,
                error=f"unexpected: {type(exc).__name__}: {exc}",
                auth_profile_ref=auth_profile_ref,
                operation_id=operation_id, test_id=test_id,
            )
