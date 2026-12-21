"""Pydantic schema for MAXAPI test-case YAML files.

Validates each test case at load time against the mandatory field list
from the M1 review: test_id, version, name, owasp_category, objective,
applicability, required_roles, preconditions, expected_secure_behaviour,
vulnerability_indicators, verification_assertions, evidence_requirements,
safety_classification, manual_review_required, known_limitations.

Invalid YAML is logged and skipped — never crashes the loader.
"""
from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field

# Phase 1 — extended schema types
from maxapi.test_library.mutations import RequestMutation
from maxapi.test_library.logic import AssertionLogic


class SafetyClassification(str, Enum):
    SAFE = "safe"
    CAUTION = "caution"
    DANGEROUS = "dangerous"


class RiskLevel(str, Enum):
    """Phase 1 — per directive §6: "Provide explicit execution risk levels."
    Distinct from SafetyClassification:
    - SAFE       — read-only, no side effects (e.g. GET status code check)
    - CAUTION    — may trigger logs, no data change (e.g. auth probe)
    - ELEVATED   — touches auth/rate, could trip alarms (e.g. expired token test)
    - DANGEROUS  — requires explicit approval (e.g. resource exhaustion probe)
    """
    SAFE = "safe"
    CAUTION = "caution"
    ELEVATED = "elevated"
    DANGEROUS = "dangerous"


class FixtureRef(BaseModel):
    """Phase 1 — reference to a test fixture that exercises this test.

    A fixture is a small mock-API script or fixture file with a known
    expected outcome. Per directive Phase 1: "positive and negative fixtures."
    """
    path: str
    description: str
    expected_outcome: str  # "PASSED" | "POTENTIAL" | "INCONCLUSIVE"

    model_config = ConfigDict(extra="forbid")


class VerificationAssertion(BaseModel):
    """One assertion a check will make against a response."""
    kind: str = Field(..., description="e.g. 'status_code_in', 'body_contains', 'header_missing'")
    params: dict = Field(default_factory=dict)
    description: str | None = None


class TestCaseDefinition(BaseModel):
    """A single test case loaded from library/test_cases/<category>/<id>.yaml."""

    __test__ = False  # not a pytest test class

    test_id: str = Field(..., min_length=3, description="Stable test ID e.g. AUTHZ-BOLA-001")
    version: str = Field(..., description="Semver of this test case definition")
    name: str
    description: str
    owasp_category: str = Field(..., description="e.g. 'API1:2023'")
    objective: str

    applicability: str = Field(..., description="Prose description; actual rule is in Python")
    required_roles: list[str] = Field(default_factory=list)
    preconditions: list[str] = Field(default_factory=list)

    expected_secure_behaviour: str
    vulnerability_indicators: list[str] = Field(default_factory=list)

    verification_assertions: list[VerificationAssertion] = Field(default_factory=list)
    evidence_requirements: list[str] = Field(default_factory=list)

    safety_classification: SafetyClassification = SafetyClassification.SAFE
    manual_review_required: bool = True
    known_limitations: list[str] = Field(default_factory=list)
    execution_limitations: dict = Field(default_factory=dict)

    # ── Phase 1: extended framework ──────────────────────────
    request_mutations: list[RequestMutation] = Field(default_factory=list)
    """Safe allowlisted transformations applied to the base request —
    e.g. http_method override (OPTIONS for CORS), header_override for
    expired-token tests, path_suffix for traversal probes."""

    request_sequence: list[list[RequestMutation]] = Field(default_factory=list)
    """Phase 6 — optional multi-request sequence. Each inner list is one
    request's mutations; the executor sends one request per step and
    collects all exchanges. Empty list = today's single-request behaviour
    (request_mutations). A sequence of length 1 is equivalent to a single
    request."""

    assertion_logic: AssertionLogic = Field(default_factory=AssertionLogic)
    """How the verdict is derived from assertion results —
    all_must_pass, any_failure_flags, any_pass_means_secure, cross_compare."""

    risk_level: RiskLevel = RiskLevel.SAFE
    """Explicit execution risk level. DANGEROUS requires additional approval."""

    positive_fixture: FixtureRef | None = None
    """Fixture where the test SHOULD produce PASSED (secure endpoint)."""

    negative_fixture: FixtureRef | None = None
    """Fixture where the test SHOULD produce POTENTIAL (vulnerable endpoint)."""

    remediation: str | None = None
    """Filling these in — Phase 3 will populate every test with concrete
    remediation guidance for the finding class."""

    manual_validation_steps: list[str] = Field(default_factory=list)
    """If the test cannot be fully automated, human-readable steps."""

    references: list[str] = Field(default_factory=list)
    """OWASP, CWE, or other references supporting this test."""

    model_config = ConfigDict(extra="forbid")  # typos in YAML are caught, not silently ignored


class TestOutcome(str, Enum):
    """Result of a check() execution — does NOT become a Finding directly.

    Findings are created by M8's verification engine from TestOutcomes plus
    human review. M5 only defines the outcome enum.
    """

    __test__ = False  # not a pytest test class

    __test__ = False  # not a pytest test class

    __test__ = False  # not a pytest test class
    NOT_IMPLEMENTED_YET = "not_implemented_yet"  # M5 stub value
    PASSED = "passed"
    POTENTIAL = "potential"
    INCONCLUSIVE = "inconclusive"
    NOT_APPLICABLE = "not_applicable"
    BLOCKED = "blocked"
    ERROR = "error"
