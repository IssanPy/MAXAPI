"""Test-case registry — the honest view of what MAXAPI can and cannot test.

This module is the single source of truth for:
- What test cases are loaded (from `library/test_cases/`)
- Which OWASP categories are covered vs NOT_IMPLEMENTED
- What the manual test plan must tell the tester when a category is not implemented

Design rule (from manager's M1 review): "Do not let a report suggest that an
API was comprehensively tested when six OWASP categories were not implemented."
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from maxapi.test_library.loader import LoadedTestCase, load_library


# OWASP API Security Top 10 2023 — every category is listed here.
# `implemented=True` means MAXAPI v1.0 ships real deterministic tests for it.
# Anything else appears in the manual test plan as "manual test recommended."
OWASP_CATEGORIES: dict[str, tuple[str, bool]] = {
    "API1:2023": ("Broken Object Level Authorization", True),
    "API2:2023": ("Broken Authentication", True),
    "API3:2023": ("Broken Object Property Level Authorization", True),   # Phase 3: BOPLA-001
    "API4:2023": ("Unrestricted Resource Consumption", True),             # Phase 3: RESOURCE-001
    "API5:2023": ("Broken Function Level Authorization", True),
    "API6:2023": ("Unrestricted Access to Sensitive Business Flows", True),  # Phase 3: FLOW-001
    "API7:2023": ("Server Side Request Forgery", True),                   # Phase 3: SSRF-001
    "API8:2023": ("Security Misconfiguration", True),
    "API9:2023": ("Improper Inventory Management", True),                 # Phase 3: INVENTORY-001
    "API10:2023": ("Unsafe Consumption of APIs", True),                   # Phase 3: UNSAFE-CONSUME-001
}


@dataclass
class Registry:
    cases: dict[str, LoadedTestCase]

    def get(self, test_id: str) -> LoadedTestCase | None:
        return self.cases.get(test_id)

    def list_all(self) -> list[LoadedTestCase]:
        return list(self.cases.values())

    def list_by_owasp(self, category: str) -> list[LoadedTestCase]:
        return [c for c in self.cases.values() if c.owasp_category == category]

    def implemented_categories(self) -> list[str]:
        return [cat for cat, (_n, impl) in OWASP_CATEGORIES.items() if impl]

    def not_implemented_categories(self) -> list[str]:
        return [cat for cat, (_n, impl) in OWASP_CATEGORIES.items() if not impl]


def build_registry(library_dir: Path | None = None) -> Registry:
    """Load all valid test case YAMLs from `library_dir` and build a registry."""
    loaded = load_library(library_dir)
    return Registry(cases={c.test_id: c for c in loaded})


def manual_test_plan_section() -> list[dict]:
    """Return the manual test plan entries for NOT_IMPLEMENTED OWASP categories.

    Phase 3: all 10 OWASP API Security Top 10 categories are now implemented.
    When no categories are unimplemented, returns a single positive entry
    confirming full OWASP Top 10 coverage so the report's "Manual Testing
    Requirements" section can show it rather than appearing empty.

    Each entry has:
    - category: e.g. "API3:2023" or "NONE" for the all-implemented message
    - name: human name
    - status: "NOT_IMPLEMENTED — manual test recommended" OR "ALL_IMPLEMENTED"
    - recommendation: what the tester should do
    """
    # Phase 3: if all 10 categories are implemented, return a single positive entry
    unimplemented = [cat for cat, (_n, impl) in OWASP_CATEGORIES.items() if not impl]
    if not unimplemented:
        return [{
            "category": "NONE",
            "name": "All 10 OWASP API Security Top 10:2023 categories implemented",
            "status": "ALL_IMPLEMENTED",
            "recommendation": (
                "MAXAPI v0.1.0 ships deterministic automated tests for all 10 "
                "OWASP API Security Top 10:2023 categories. Additional security "
                "testing beyond the OWASP Top 10 is still recommended for "
                "comprehensive coverage (authentication nuances, business logic, "
                "dependency chains, infrastructure)."
            ),
        }]

    recommendations = {
        "API3:2023": "Manually verify that response bodies do not expose properties the requester shouldn't see (e.g. admin-only fields).",
        "API4:2023": "Manually verify rate limits, payload size caps, and resource consumption guards.",
        "API6:2023": "Manually review business flow rate limits (e.g. purchase, signup) and abuse resistance.",
        "API7:2023": "Manually test SSRF via URL-accepting parameters — requires careful scope authorization.",
        "API9:2023": "Manually compare the inventory against live endpoints; check for shadow/old API versions.",
        "API10:2023": "Manually review third-party API integrations for input validation and TLS enforcement.",
    }
    out: list[dict] = []
    for cat, (name, impl) in OWASP_CATEGORIES.items():
        if not impl:
            out.append({
                "category": cat,
                "name": name,
                "status": "NOT_IMPLEMENTED — manual test recommended",
                "recommendation": recommendations.get(cat, "Manual review required."),
            })
    return out


def build_registry_with_fallback(library_dir=None):
    """build_registry() with a fallback to the repo-shipped library.

    The YAML definitions ship in <repo>/library/test_cases. A fresh
    MAXAPI_HOME has no library/ — health flags it degraded and the planner
    would see 0 definitions. This helper tries the caller/home dir first,
    then the repo-relative shipped library.
    """
    from pathlib import Path as _P
    reg = build_registry(library_dir)
    if reg.list_all():
        return reg
    # fallback: the library shipped next to the package
    repo_lib = _P(__file__).resolve().parent.parent.parent / "library" / "test_cases"
    # in-package copy (installed via package-data for pip installs)
    in_package_lib = _P(__file__).resolve().parent / "cases"
    if in_package_lib.exists() and in_package_lib != library_dir:
        reg2 = build_registry(in_package_lib)
        if reg2.list_all():
            return reg2
    if repo_lib.exists() and repo_lib != library_dir:
        reg2 = build_registry(repo_lib)
        if reg2.list_all():
            return reg2
    return reg
