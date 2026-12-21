"""Request mutation framework for MAXAPI (Phase 1).

A RequestMutation is a SAFE, ALLOWLISTED transformation applied to a base
operation request. Test definitions declare mutations; the executor applies
them. No arbitrary Python, no eval, no shell — allowlisted kinds only.

Ten supported mutation kinds:
- http_method          — override the HTTP method (e.g. OPTIONS for CORS)
- header_override      — set a header (e.g. Authorization: Bearer {EXPIRED})
- header_remove        — remove a header (e.g. drop auth for anonymous test)
- query_append         — add a query param
- query_remove         — remove a query param
- path_suffix          — append to the path (e.g. /__probe, /%2e%2e/)
- body_field           — add/replace a JSON body field
- body_raw             — replace the entire body (injection payloads)
- origin_header        — set Origin header (for CORS tests)
- content_type         — set Content-Type header

Placeholders like {OTHER_USER_ID} are resolved by the executor at runtime;
unresolved placeholders become BLOCKED (never sent as literal text).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

from pydantic import BaseModel, Field


# The allowlist — directive §4: "Use an allowlisted set of supported
# request operations and assertion types."
ALLOWED_MUTATION_KINDS = frozenset({
    "http_method",
    "header_override",
    "header_remove",
    "query_append",
    "query_remove",
    "path_suffix",
    "body_field",
    "body_raw",
    "origin_header",
    "content_type",
    # Phase 5 — payload-carrying injection mutations
    "query_inject",
    "path_inject",
    "body_inject",
    # Phase 7 — SSRF URL probe mutation
    "ssrf_url",
    # Phase 8 — GraphQL probe mutations (fixed query documents)
    "graphql_introspection",
    "graphql_deep_query",
    "graphql_alias_overload",
})

# Phase 8 — the fixed GraphQL probe documents. Non-destructive: introspection
# (read schema), a depth-10 nested query (test depth limits), and 50 aliases
# of __typename (test alias overloading). No mutation operations, no writes.
GRAPHQL_PROBES: dict[str, str] = {
    "graphql_introspection": "{__schema{types{name kind}}}",
    "graphql_deep_query": (
        "query DeepProbe " + "{ a " * 10 + "{ __typename } " + "} " * 10 + "}"
    ),
    "graphql_alias_overload": (
        "{ " + " ".join(f"a{i}: __typename" for i in range(50)) + " }"
    ),
}

# Phase 7 — the ONLY SSRF probe URLs a mutation may carry.
# Non-destructive internal/loopback/file-scheme targets only. No real
# internal service the operator has not authorized, no destructive
# gopher commands (just _PING), no cloud-metadata write paths.
SSRF_PAYLOADS: frozenset[str] = frozenset({
    "http://127.0.0.1/",
    "http://169.254.169.254/latest/meta-data/",
    "file:///etc/hostname",
    "http://[::1]/",
    "gopher://127.0.0.1:6379/_PING",
})

# Phase 5 — the ONLY payloads an injection mutation may carry.
# Deliberately small and non-destructive: no DROP/DELETE/shell-exec/write.
# Unknown payloads are rejected at RequestMutation construction time.
INJECTION_PAYLOADS: frozenset[str] = frozenset({
    "'",
    "\"",
    "1' OR '1'='1",
    "<script>alert(1)</script>",
    "../etc/passwd",
    "{{7*7}}",
    "$(id)",
    '{"$ne": null}',
})


class RequestMutation(BaseModel):
    """One allowed transformation to apply to a base operation request."""
    kind: str = Field(..., min_length=1)
    params: dict = Field(default_factory=dict)
    description: str | None = None
    placeholder: str | None = None  # e.g. "{OTHER_USER_ID}"

    model_config = {"extra": "forbid"}

    def model_post_init(self, __context) -> None:
        if self.kind not in ALLOWED_MUTATION_KINDS:
            raise ValueError(
                f"mutation kind {self.kind!r} is not allowlisted; "
                f"allowed: {sorted(ALLOWED_MUTATION_KINDS)}"
            )
        # Phase 5 — injection mutations must carry a payload from the
        # safe allowlist. Unknown payload -> rejected here (same
        # fail-closed pattern as unknown kind).
        if self.kind.endswith("_inject"):
            payload = self.params.get("payload")
            if payload not in INJECTION_PAYLOADS:
                raise ValueError(
                    f"injection payload {payload!r} is not in the safe "
                    f"allowlist; allowed payloads: {sorted(INJECTION_PAYLOADS)}"
                )
        # Phase 7 — ssrf_url must carry a URL from the SSRF allowlist.
        if self.kind == "ssrf_url":
            if not self.params:
                raise ValueError("ssrf_url requires at least one <param>: <url> entry")
            for _k, v in self.params.items():
                if v not in SSRF_PAYLOADS:
                    raise ValueError(
                        f"SSRF url {v!r} is not in the safe allowlist; "
                        f"allowed: {sorted(SSRF_PAYLOADS)}"
                    )


@dataclass
class MutatedRequest:
    """The result of applying mutations to a base request."""
    method: str
    url: str
    headers: dict[str, str] = field(default_factory=dict)
    body: str | None = None
    blocked_reason: str | None = None  # non-None if a placeholder couldn't be resolved


def apply_mutations(
    *,
    base_method: str,
    base_url: str,
    base_headers: dict[str, str],
    base_body: str | None,
    mutations: list[RequestMutation],
    placeholders: dict[str, str] | None = None,
) -> MutatedRequest:
    """Apply a list of RequestMutations to a base request.

    Returns a MutatedRequest. If a placeholder in a mutation cannot be
    resolved, `blocked_reason` is set — the caller (executor) must treat
    this as BLOCKED (never send the literal placeholder text).
    """
    placeholders = placeholders or {}
    method = base_method
    url = base_url
    headers = dict(base_headers)
    body = base_body
    blocked: str | None = None

    def _resolve(value: str) -> str | None:
        """Resolve {PLACEHOLDER} tokens. Return None if any is unresolvable."""
        import re
        def repl(m):
            key = m.group(1)
            if key in placeholders:
                return placeholders[key]
            return "__UNRESOLVED__"
        resolved = re.sub(r"\{([A-Z0-9_]+)\}", repl, value)
        if "__UNRESOLVED__" in resolved:
            return None
        return resolved

    for m in mutations:
        kind = m.kind
        params = m.params or {}

        if kind == "http_method":
            method = str(params.get("value", method)).upper()

        elif kind == "header_override":
            for k, v in params.items():
                resolved = _resolve(str(v))
                if resolved is None:
                    blocked = f"header_override {k!r}: unresolved placeholder"
                    break
                headers[k] = resolved

        elif kind == "header_remove":
            names = params.get("names", [])
            for n in names:
                headers.pop(n, None)

        elif kind == "query_append":
            qs = "&".join(
                f"{k}={_resolve(str(v)) or v}" for k, v in params.items()
            )
            if qs:
                sep = "&" if "?" in url else "?"
                url = f"{url}{sep}{qs}"

        elif kind == "query_remove":
            from urllib.parse import parse_qs, urlencode, urlparse, urlunparse
            names = set(params.get("names", []))
            parts = urlparse(url)
            q = {k: v for k, v in parse_qs(parts.query).items() if k not in names}
            url = urlunparse(parts._replace(query=urlencode(q, doseq=True)))

        elif kind == "path_suffix":
            suffix = str(params.get("value", ""))
            resolved = _resolve(suffix)
            if resolved is None:
                blocked = f"path_suffix: unresolved placeholder in {suffix!r}"
                break
            url = url.rstrip("/") + "/" + resolved.lstrip("/")

        elif kind == "body_field":
            # Add/replace a JSON body field. Base body must be JSON or None.
            import json
            if body:
                try:
                    parsed = json.loads(body)
                except json.JSONDecodeError:
                    blocked = "body_field requires a JSON base body"
                    break
            else:
                parsed = {}
            if not isinstance(parsed, dict):
                blocked = "body_field requires a JSON object base body"
                break
            for k, v in params.items():
                if isinstance(v, str):
                    r = _resolve(v)
                    if r is None:
                        blocked = f"body_field {k!r}: unresolved placeholder"
                        break
                    parsed[k] = r
                else:
                    parsed[k] = v
            body = json.dumps(parsed)

        elif kind == "body_raw":
            raw = str(params.get("value", ""))
            r = _resolve(raw)
            if r is None:
                blocked = "body_raw: unresolved placeholder"
                break
            body = r

        elif kind == "origin_header":
            origin = str(params.get("value", "https://evil.example"))
            r = _resolve(origin)
            headers["Origin"] = r or origin

        elif kind == "content_type":
            ct = str(params.get("value", "application/json"))
            headers["Content-Type"] = ct

        # ── Phase 5 — injection payload mutations ──────────────
        elif kind == "query_inject":
            from urllib.parse import quote
            field = str(params.get("field", "q"))
            payload = str(params["payload"])
            sep = "&" if "?" in url else "?"
            url = f"{url}{sep}{field}={quote(payload, safe='')}"

        elif kind == "path_inject":
            payload = str(params["payload"])
            # Replace a {name} path segment with the raw payload.
            # Deliberately NOT percent-encoded: the probe must send the
            # raw bytes so the target actually receives the payload.
            import re
            url = re.sub(r"\{[A-Za-z0-9_]+\}", payload, url, count=1)

        elif kind == "body_inject":
            import json
            field = str(params.get("field", "q"))
            payload = str(params["payload"])
            data = {}
            if body:
                try:
                    data = json.loads(body)
                except Exception:
                    data = {}
            if not isinstance(data, dict):
                data = {}
            data[field] = payload
            body = json.dumps(data)

        # ── Phase 7 — SSRF URL probe mutation ──────────────────
        elif kind == "ssrf_url":
            # params: {<param_name>: <ssrf_url>}. Route to body if the base
            # body is JSON-parseable, else to the query string (same routing
            # heuristic as body_field vs query_append).
            import json
            placed_in_body = False
            if body:
                try:
                    parsed = json.loads(body)
                    if isinstance(parsed, dict):
                        for k, v in params.items():
                            parsed[k] = str(v)
                        body = json.dumps(parsed)
                        placed_in_body = True
                except json.JSONDecodeError:
                    pass
            if not placed_in_body:
                qs = "&".join(f"{k}={v}" for k, v in params.items())
                if qs:
                    sep = "&" if "?" in url else "?"
                    url = f"{url}{sep}{qs}"

        # ── Phase 8 — GraphQL probe mutations ──────────────────
        elif kind in GRAPHQL_PROBES:
            # Fixed probe document — no params. Sets the JSON body +
            # Content-Type, and puts the kind in a header so the evidence
            # records which probe was sent.
            import json
            body = json.dumps({"query": GRAPHQL_PROBES[kind], "variables": {}})
            headers["Content-Type"] = "application/json"
            headers["X-MAXAPI-GraphQL-Probe"] = kind

        # (any unknown kind already rejected by RequestMutation.model_post_init)

    return MutatedRequest(
        method=method, url=url, headers=headers,
        body=body, blocked_reason=blocked,
    )
