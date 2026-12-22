"""Execution engine for MAXAPI (M7).

Orchestrates:
- TestPlan (M6) → iterates PLANNED entries
- ScopeGuard (M7B) → checks each request BEFORE sending (hard block)
- HttpClient (M7A) → executes with timeout + size cap
- RateLimiter (M7C) → throttles
- Checkpoint (M7C) → skips completed, records after each test
- EvidenceStore (M7D) → content-addressed save

Concurrency: `workers` Semaphore bounds in-flight requests.
Rate: `requests_per_second` RateLimiter bounds req/sec.

Scope refusal:
- If ScopeGuard raises ScopeViolation, the test is recorded BLOCKED
- The HTTP request is NEVER made
- This is the single most important correctness property in M7

M7 executes ONE probe request per planned test with a diagnostic shape.
The actual assertion logic (M8) is not here yet — M7's job is to make the
execution layer safe, evidenced, checkpointed, and resumable.

Persisting to test_executions table:
- Each executed test -> a TestExecution row with:
  - assessment_id, operation_id, test_id, test_version
  - status (M7 uses COMPLETED for a sent request; M8 will refine to
    PASSED/POTENTIAL/etc based on assertion results)
  - started_at / finished_at
  - auth_profile_ref, business_role
  - result JSON: { "evidence_id": ..., "status_code": ..., "error": ... }

M8 will REPLACE the "status" values here with verification results.
"""
from __future__ import annotations

import asyncio
import hashlib
import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from urllib.parse import urlsplit
from pathlib import Path

from sqlalchemy.orm import Session

from maxapi.auth.credentials import resolve_secret
from maxapi.evidence.store import EvidenceStore
from maxapi.executor.checkpoint import Checkpoint
from maxapi.executor.http_client import CapturedExchange, HttpClient
from maxapi.executor.rate_limiter import RateLimiter
from maxapi.executor.scope_guard import ScopeConfig, ScopeGuard, ScopeViolation
from maxapi.intelligence.planner import PlanStatus, TestPlan
from maxapi.storage.models import (
    AuthProfile,
    Operation,
    TestExecution,
)

_LOG = logging.getLogger("maxapi.executor.engine")


@dataclass
class TestExecutionResult:
    operation_id: str
    test_id: str
    status: str  # "completed" | "blocked" | "skipped" | "error"
    evidence_id: str | None = None
    status_code: int | None = None
    error: str | None = None
    evidence_ids: list[str] = field(default_factory=list)  # Phase 6: per-sequence-request
    requests_sent: int = 0  # Phase 6


@dataclass
class EngineConfig:
    workers: int = 8
    requests_per_second: float = 10.0
    timeout_seconds: float = 30.0
    scope: ScopeConfig | None = None
    checkpoint_dir: Path | None = None
    retries: int = 0              # M19: retry transient connect/timeout errors
    retry_all_methods: bool = False  # M19: default — retry only idempotent methods


@dataclass
class EngineResult:
    assessment_id: str
    executed: list[TestExecutionResult] = field(default_factory=list)
    skipped_completed: int = 0
    blocked: int = 0
    errors: int = 0

    @property
    def total_attempted(self) -> int:
        return len(self.executed)


def _plan_fingerprint(plan: TestPlan) -> str:
    """Stable hash of a plan's PLANNED entries — used for checkpoint validation."""
    keys = sorted(f"{e.operation_id}|{e.test_id}" for e in plan.planned)
    return hashlib.sha256("\n".join(keys).encode("utf-8")).hexdigest()[:16]


def _build_request_url(operation: Operation) -> str:
    """Build the full URL for an operation.

    Prefers `original_url_template` (which preserves scheme + host + port
    from the source) over reconstructing from `host`. Falls back to https +
    host + path if no template is available.

    For M7's probe we use the operation's `normalized_path` (with {param}
    placeholders intact) — no path-param substitution yet. M8 will fill in
    real values. The server receiving the literal `{id}` path will 404 or
    return a validation error, which is fine for M7's diagnostic purpose.
    """
    if operation.original_url_template:
        parts = urlsplit(operation.original_url_template)
        scheme = parts.scheme or "https"
        host = parts.hostname or operation.host or "localhost"
        port = parts.port
        netloc = f"{host}:{port}" if port else host
        return f"{scheme}://{netloc}{operation.normalized_path}"

    # No template — construct from host (best effort; port will be default)
    host = operation.host or "localhost"
    return f"https://{host}{operation.normalized_path}"


def _build_request_for_test(
    operation: Operation,
    test_id: str,
    auth_profile: AuthProfile | None,
    test_definition=None,
    override_mutations=None,
) -> tuple[str, str, dict[str, str], str | None]:
    """Build the probe request for one (operation, test) pair.

    Phase 3: honors the test definition's request_mutations (Phase 1 schema).
    - http_method override (e.g. OPTIONS for CORS preflight)
    - header_override / header_remove
    - query_append / query_remove
    - path_suffix
    - body_field / body_raw
    - content_type / origin_header

    Also applies the auth header from the auth_profile (M7 behavior preserved).
    Returns (method, url, headers, body). If a mutation has an unresolved
    placeholder, returns an exchange with error='blocked: ...' — the caller
    must NOT send the request.
    """
    from maxapi.test_library.mutations import apply_mutations

    url = _build_request_url(operation)
    headers: dict[str, str] = {"User-Agent": "MAXAPI/0.1", "Accept": "*/*"}
    body: str | None = None

    # Phase 2b — resolve auth credential from config (new) or secret_ref (legacy)
    if auth_profile is not None:
        _secret = None
        _cfg_dict = getattr(auth_profile, "config", None) or {}
        if isinstance(_cfg_dict, dict):
            for _k in ("token", "api_key", "secret"):
                if _cfg_dict.get(_k):
                    _secret = _cfg_dict[_k]
                    break
        if _secret is None and auth_profile.secret_ref:
            try:
                _secret = resolve_secret(auth_profile.secret_ref)
            except Exception:
                _secret = auth_profile.secret_ref
        if _secret:
            _atype = (auth_profile.auth_type or "").lower()
            if _atype == "bearer":
                headers["Authorization"] = f"Bearer {_secret}"
            elif _atype == "api_key":
                _hdr_name = "X-API-Key"
                _c2 = getattr(auth_profile, "config", None) or {}
                if isinstance(_c2, dict) and _c2.get("api_key_header"):
                    _hdr_name = _c2["api_key_header"]
                headers[_hdr_name] = _secret
            elif _atype == "basic":
                import base64 as _b64
                headers["Authorization"] = "Basic " + _b64.b64encode(_secret.encode()).decode()

    # Phase 3: apply test definition mutations (if any).
    # Phase 6: `override_mutations` (a sequence step) takes precedence.
    # An empty list (override_mutations=[]) means "send the base request
    # unchanged this step" — distinct from None ("no override, use the
    # test definition's mutations").
    mutations = []
    if override_mutations is not None:
        mutations = list(override_mutations)
    elif test_definition is not None:
        try:
            mutations = list(test_definition.request_mutations or [])
        except Exception:
            mutations = []

    if mutations:
        from maxapi.executor.scope_guard import ScopeViolation  # noqa: F401
        mutated = apply_mutations(
            base_method=operation.method,
            base_url=url,
            base_headers=headers,
            base_body=body,
            mutations=mutations,
            placeholders={},  # Phase 4 will provide identity placeholders
        )
        if mutated.blocked_reason:
            # Cannot send — mark as blocked. The caller treats this as
            # an exchange with error='blocked: ...' (never sent).
            return ("__BLOCKED__", url, {}, None)
        return mutated.method, mutated.url, mutated.headers, mutated.body

    return operation.method, url, headers, body


class Executor:
    def __init__(self, config: EngineConfig) -> None:
        self._cfg = config
        # REFUSE if no scope — the manager's "explicit authorization" rule
        if self._cfg.scope is None:
            raise ScopeViolation(
                "Executor requires explicit ScopeConfig — "
                "refusing to run without authorized scope"
            )
        if not self._cfg.scope.allowed_hosts:
            raise ScopeViolation(
                "ScopeConfig.allowed_hosts is empty — "
                "refusing to run without at least one allowed host"
            )
        self._guard = ScopeGuard(self._cfg.scope)
        self._client = HttpClient(timeout_seconds=self._cfg.timeout_seconds)
        self._limiter = RateLimiter(requests_per_second=self._cfg.requests_per_second)
        import asyncio as _aio
        self._cancel = _aio.Event()   # M19: cooperative cancellation

    def cancel(self) -> None:
        """Request cancellation — checked between requests (cooperative)."""
        self._cancel.set()

    async def _send_with_retry(self, method, url, headers, body, *,
                               op_id, test_id, auth_profile_ref):
        """Send one request; retry transient connect/timeout errors (M19).

        Retry only when retries>0, and only idempotent methods
        (GET/HEAD/OPTIONS) unless retry_all_methods=True.
        """
        idempotent = method.upper() in ("GET", "HEAD", "OPTIONS")
        attempts = 1 + (self._cfg.retries if (idempotent or self._cfg.retry_all_methods) else 0)
        last = None
        for i in range(attempts):
            ex = await self._client.execute(
                method=method, url=url, headers=headers, body=body,
                operation_id=op_id, test_id=test_id,
                auth_profile_ref=auth_profile_ref,
            )
            last = ex
            transient = bool(ex.response is None and ex.error and (
                ex.error.startswith("timeout") or ex.error.startswith("request error")
            ))
            if not transient:
                return ex
        return last

    async def execute_plan(
        self,
        session: Session,
        assessment_id: str,
        plan: TestPlan,
        operations_by_id: dict[str, Operation],
        auth_profiles_by_ref: dict[str, AuthProfile],
        registry=None,
        progress_callback=None,
    ) -> EngineResult:
        """Execute all PLANNED entries in `plan`, checkpointing as we go."""
        fingerprint = _plan_fingerprint(plan)
        cp_path = (self._cfg.checkpoint_dir or Path(".")) / f"checkpoint-{assessment_id}.json"
        # (Phase 2) — checkpoint path also depends on the assessment's config
        # digest so a re-plan after adding a profile/ownership map gets a fresh
        # file instead of skipping all previously-completed (op, test) pairs.
        try:
            from maxapi.storage.models import Assessment as _A
            _a = session.get(_A, assessment_id)
            _cfg_digest = ""
            if _a is not None:
                import hashlib as _hl, json as _json
                _cfg_digest = _hl.sha256(_json.dumps(
                    {"omap": bool((_a.config or {}).get("ownership_map")),
                     "profile": _a.profile or ""}, sort_keys=True).encode()).hexdigest()[:12]
            if _cfg_digest:
                _digest_path = cp_path.with_name(cp_path.stem + f"-{_cfg_digest}" + cp_path.suffix)
                # Legacy fallback: an older checkpoint written before the
                # config-digest suffix existed is still valid for the same
                # (assessment, plan fingerprint). Prefer the new path, but
                # read the unsuffixed one if it's the only one present.
                if _digest_path.exists() or not cp_path.exists():
                    cp_path = _digest_path
        except Exception:
            pass
        checkpoint = Checkpoint.load_or_fresh(cp_path, assessment_id, fingerprint)

        evidence_store = EvidenceStore()

        result = EngineResult(assessment_id=assessment_id)
        sem = asyncio.Semaphore(self._cfg.workers)

        async def _run_one(entry) -> TestExecutionResult:
            op_id, test_id = entry.operation_id, entry.test_id

            # Skip if already completed on a previous run
            if checkpoint.is_completed(op_id, test_id):
                return TestExecutionResult(op_id, test_id, "skipped")

            operation = operations_by_id.get(op_id)
            if operation is None:
                return TestExecutionResult(op_id, test_id, "error",
                                           error="operation not found in DB")

            auth_profile = None
            if operation.auth_requirements:
                # M7: use the first auth profile available (M8 will select per role)
                auth_profile = next(iter(auth_profiles_by_ref.values()), None)

            # Phase 3: look up test_definition from registry (if provided)
            # and pass to _build_request_for_test so request_mutations apply
            test_def = None
            if registry is not None:
                try:
                    loaded = registry.get(test_id)
                    if loaded is not None:
                        test_def = loaded.definition
                except Exception:
                    pass
            # Phase 6 — build the request list for this (op, test).
            # If the test definition declares a request_sequence, each step is
            # one request (mutations applied to the same base operation),
            # capped at entry.max_requests. Otherwise: the classic single
            # request via request_mutations (unchanged behaviour).
            seq_steps = None
            if test_def is not None and getattr(test_def, "request_sequence", None):
                cap = max(1, int(getattr(entry, "max_requests", 1) or 1))
                seq_steps = test_def.request_sequence[:cap]
            # TASK 3e — cross_compare needs TWO identity requests: one as the
            # baseline identity (cross_compare_ref) and one as the other profile.
            # verify_sequence() consumes both and produces potential/passed.
            _is_cross_compare = False
            _baseline_ref = None
            _probe_profile = None
            if test_def is not None and auth_profiles_by_ref and len(auth_profiles_by_ref) >= 2:
                _logic = getattr(test_def, "assertion_logic", None)
                _mode = getattr(_logic, "mode", None)
                _mode_val = getattr(_mode, "value", _mode)
                if str(_mode_val) == "cross_compare":
                    _is_cross_compare = True
                    _baseline_ref = getattr(_logic, "cross_compare_ref", None)
                    # baseline identity = the profile named by cross_compare_ref
                    # (fallback: first profile). Probe = any OTHER profile.
                    _baseline_profile = (
                        auth_profiles_by_ref.get(_baseline_ref)
                        if _baseline_ref else None
                    ) or next(iter(auth_profiles_by_ref.values()), None)
                    _probe_profile = next(
                        (pr for ref, pr in auth_profiles_by_ref.items()
                         if _baseline_profile is None
                         or pr.profile_ref != _baseline_profile.profile_ref),
                        None,
                    )
                    if _baseline_profile is not None:
                        auth_profile = _baseline_profile  # for the TE row's auth_profile_ref

            if seq_steps:
                requests_to_send = [
                    _build_request_for_test(
                        operation, test_id, auth_profile,
                        test_definition=test_def,
                        override_mutations=step,
                    )
                    for step in seq_steps
                ]
            elif _is_cross_compare and _probe_profile is not None:
                # request 1: baseline identity (user_a → own object)
                # request 2: probe identity (user_b → user_a's object)
                requests_to_send = [
                    _build_request_for_test(
                        operation, test_id, auth_profile,
                        test_definition=test_def,
                    ),
                    _build_request_for_test(
                        operation, test_id, _probe_profile,
                        test_definition=test_def,
                    ),
                ]
            else:
                requests_to_send = [
                    _build_request_for_test(
                        operation, test_id, auth_profile,
                        test_definition=test_def,
                    )
                ]

            # SCOPE GUARD — check ALL requests BEFORE any network activity
            for method, url, headers, body in requests_to_send:
                try:
                    self._guard.check(method, url)
                except ScopeViolation as exc:
                    _LOG.info("scope blocked: %s %s — %s", method, url, exc)
                    checkpoint.record_failed(op_id, test_id)
                    checkpoint.save_atomic(cp_path)
                    return TestExecutionResult(op_id, test_id, "blocked", error=str(exc))

            # Execute each request (rate-limited, concurrency-bounded).
            exchanges = []
            evidence_ids: list[str] = []
            for method, url, headers, body in requests_to_send:
                if self._cancel.is_set():   # M19 cooperative cancellation
                    return TestExecutionResult(op_id, test_id, "skipped",
                                               error="cancelled")
                await self._limiter.acquire()
                async with sem:
                    exchange = await self._send_with_retry(
                        method, url, headers, body,
                        op_id=op_id, test_id=test_id,
                        auth_profile_ref=auth_profile.profile_ref if auth_profile else None,
                    )
                ev_dict = _exchange_to_dict(exchange)
                evidence_id, _ev_path = evidence_store.save(assessment_id, ev_dict)
                evidence_ids.append(evidence_id)
                exchanges.append(exchange)

            # TASK 3f — for cross_compare tests, attach the baseline identity's
            # response to the LAST (probe) exchange so verify_exchange() can
            # extract baseline_value and run cross_identity_* assertions.
            if _is_cross_compare and len(exchanges) >= 2 and _baseline_ref:
                try:
                    _baseline_resp = exchanges[0].response
                    if _baseline_resp is not None:
                        exchanges[-1].baseline = {_baseline_ref: _baseline_resp}
                except Exception:
                    pass

            primary = exchanges[0] if exchanges else None
            evidence_id = evidence_ids[0] if evidence_ids else None
            any_response = any(e.response is not None for e in exchanges)
            status = "completed" if any_response else "error"

            # Phase 6 — derive the verdict from the LAST exchange of a
            # sequence (the replay), not from the first. For a single
            # request this is equivalent to verifying exchanges[0].
            verdict = None
            if test_def is not None and exchanges:
                try:
                    from maxapi.verification.engine import verify_sequence
                    verdict = verify_sequence(exchanges, test_def)
                except Exception:
                    verdict = None

            # Phase 10 — the persisted status is the VERDICT when we have one
            # (passed / potential / inconclusive / blocked / error), so
            # compute_execution_coverage counts it. Falls back to the
            # transport status ("completed"/"error") when no verdict exists
            # (no test_definition supplied).
            if verdict is not None:
                status = verdict.outcome.value

            # Persist TestExecution row (one row per test, not per request)
            # TASK 3g — read the active run_id from session.info
            _run_id = None
            try:
                _run_id = session.info.get("current_run_id")
            except Exception:
                pass
            te = TestExecution(
                assessment_id=assessment_id,
                operation_id=op_id,
                environment_id=None,
                test_id=test_id,
                test_version=entry.test_version,
                status=status,
                auth_profile_ref=auth_profile.profile_ref if auth_profile else None,
                business_role=auth_profile.business_role if auth_profile else None,
                run_id=_run_id,
                started_at=datetime.now(timezone.utc),
                finished_at=datetime.now(timezone.utc),
                result={
                    "evidence_id": evidence_id,
                    "evidence_ids": evidence_ids,
                    "status_code": primary.response.status_code if (primary and primary.response) else None,
                    "requests_sent": len(exchanges),
                    "error": primary.error if primary else None,
                    "verdict_outcome": verdict.outcome.value if verdict else None,
                    "verdict_reason": verdict.reason if verdict else None,
                },
            )
            session.add(te)
            session.flush()   # te.id needed for the finding's execution_id

            # M15-M21 wiring gap: a POTENTIAL verdict must become a Finding row
            # (lifecycle='potential', human review later). Without this the
            # findings menu/CLI sees nothing even though the execution ran.
            try:
                if verdict is not None and verdict.outcome.value == "potential" and test_def is not None:
                    from maxapi.verification.findings import maybe_create_finding
                    maybe_create_finding(
                        session=session,
                        test_execution=te,
                        test_definition=test_def,
                        verification=verdict,
                        evidence_id=evidence_id,
                    )
            except Exception:  # noqa: BLE001 — finding creation must not kill the run
                pass

            # Checkpoint — completed for any non-error/blocked outcome
            if status in ("error", "blocked"):
                checkpoint.record_failed(op_id, test_id)
            else:
                checkpoint.record_completed(op_id, test_id, evidence_ids=evidence_ids)
            checkpoint.save_atomic(cp_path)

            return TestExecutionResult(
                operation_id=op_id, test_id=test_id, status=status,
                evidence_id=evidence_id,
                status_code=primary.response.status_code if (primary and primary.response) else None,
                error=primary.error if primary else None,
                evidence_ids=evidence_ids,
                requests_sent=len(exchanges),
            )

        # Run all planned entries (with concurrency)
        tasks = [_run_one(e) for e in plan.planned]
        results = await asyncio.gather(*tasks)

        session.commit()

        for r in results:
            if r.status == "skipped":
                result.skipped_completed += 1
            elif r.status == "blocked":
                result.blocked += 1
                result.executed.append(r)
            elif r.status == "error":
                result.errors += 1
                result.executed.append(r)
            else:
                result.executed.append(r)

        return result


def _exchange_to_dict(exchange: CapturedExchange) -> dict:
    """Serialize a CapturedExchange to a JSON-safe dict for evidence."""
    return {
        "request": {
            "method": exchange.request.method,
            "url": exchange.request.url,
            "headers": exchange.request.headers,  # already redacted
            "body": exchange.request.body,
            "timestamp": exchange.request.timestamp,
        },
        "response": (
            {
                "status_code": exchange.response.status_code,
                "headers": exchange.response.headers,  # already redacted
                "body_excerpt": exchange.response.body_excerpt,
                "body_bytes": exchange.response.body_bytes,
                "truncated": exchange.response.truncated,
                "content_type": exchange.response.content_type,
                "elapsed_ms": exchange.response.elapsed_ms,
            } if exchange.response else None
        ),
        "error": exchange.error,
        "auth_profile_ref": exchange.auth_profile_ref,
        "operation_id": exchange.operation_id,
        "test_id": exchange.test_id,
    }
