"""Baseline capture helper for Phase 4 (async).

Captures a probe response per identity so cross_identity_* assertions
have a baseline_value to compare against. Uses the real async HttpClient
so the captured responses are genuine CapturedResponse objects.
"""
from __future__ import annotations

from maxapi.executor.http_client import (
    CapturedExchange,
    CapturedResponse,
    HttpClient,
)
from tests.fixtures.phase4.identity_config import IDENTITIES


async def capture_baseline(
    client: HttpClient,
    base_url: str,
    path: str,
) -> dict[str, CapturedResponse]:
    """GET `path` as every identity; return {identity_id: CapturedResponse}."""
    baselines: dict[str, CapturedResponse] = {}
    for identity_id, ident in IDENTITIES.items():
        headers = {}
        if ident.token:
            headers["Authorization"] = f"Bearer {ident.token}"
        exchange = await client.execute(
            method="GET",
            url=f"{base_url}{path}",
            headers=headers,
            auth_profile_ref=identity_id,
        )
        if exchange.response is not None:
            baselines[identity_id] = exchange.response
    return baselines
