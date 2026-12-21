"""Scan profiles for MAXAPI.

Four cumulative profiles (per M1 §11):
- L1 RECON      — passive only, no auth probes
- L2 STANDARD   — L1 + auth token tests
- L3 ADVANCED   — L2 + authorization matrix tests (needs role matrix)
- L4 COMPREHENSIVE — L3 + any custom user-supplied tests

Tests are identified by their test_id (from the M5 library). Profiles are
cumulative: L2 includes everything in L1, L3 includes L2, L4 includes L3.

Profiles do NOT override applicability — a test in a profile's include set
is still checked by `is_applicable()` and may end up NOT_APPLICABLE or
UNPLANNED. This keeps the plan honest.
"""
from __future__ import annotations

from enum import Enum


class ScanProfile(str, Enum):
    L1 = "L1"
    L2 = "L2"
    L3 = "L3"
    L4 = "L4"


# Which test_ids each profile includes. Cumulative in planner (L4 = union of all).
# Empty at L4 = "no additional tests; L4 includes everything in L3 plus any
# custom tests the tester has added to the library".
PROFILE_INCLUSIONS: dict[ScanProfile, set[str]] = {
    ScanProfile.L1: {
        # Passive — no credentials needed, no mutation
        "MISCONF-HEADERS-001",
        "MISCONF-CORS-001",
    },
    ScanProfile.L2: {
        # L1 + auth token checks (active but safe)
        "MISCONF-HEADERS-001",
        "MISCONF-CORS-001",
        "AUTH-TOKEN-001",
        "AUTH-TOKEN-002",
    },
    ScanProfile.L3: {
        # L2 + authorization matrix tests (needs role matrix + ownership map)
        "MISCONF-HEADERS-001",
        "MISCONF-CORS-001",
        "AUTH-TOKEN-001",
        "AUTH-TOKEN-002",
        "AUTHZ-BOLA-001",
        "AUTHZ-BFLA-001",
    },
    ScanProfile.L4: {
        # L3 + everything else (future custom tests get added to the library
        # and this set automatically includes them at L4 via planner fallback)
        "MISCONF-HEADERS-001",
        "MISCONF-CORS-001",
        "AUTH-TOKEN-001",
        "AUTH-TOKEN-002",
        "AUTHZ-BOLA-001",
        "AUTHZ-BFLA-001",
    },
}


PROFILE_DESCRIPTIONS: dict[ScanProfile, str] = {
    ScanProfile.L1: "RECON — passive inventory analysis, no active probes",
    ScanProfile.L2: "STANDARD — passive + safe auth checks",
    ScanProfile.L3: "ADVANCED — L2 + role-based authorization tests",
    ScanProfile.L4: "COMPREHENSIVE — all automated tests + custom library",
}


def included_tests_for_profile(profile: ScanProfile) -> set[str]:
    """Return the test_id set this profile includes.

    L4 is treated as "everything in L3 plus any test in the library" —
    the planner handles the custom-library extension when it iterates.
    """
    return set(PROFILE_INCLUSIONS[profile])


def profile_label(profile: ScanProfile) -> str:
    return PROFILE_DESCRIPTIONS[profile]
