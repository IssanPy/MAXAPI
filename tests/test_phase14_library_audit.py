"""Phase 14 — full library audit: every YAML internally consistent."""
from __future__ import annotations

from pathlib import Path

import pytest

from maxapi.test_library.applicability import PREDICATES
from maxapi.test_library.logic import LogicMode
from maxapi.test_library.mutations import ALLOWED_MUTATION_KINDS
from maxapi.test_library.registry import (
    OWASP_CATEGORIES,
    build_registry,
)
from maxapi.verification.assertions import RUNNERS

REG = build_registry(Path("library/test_cases"))
ALL = REG.list_all()


def test_19_definitions():
    assert len(ALL) == 19


def test_every_definition_has_a_predicate():
    for c in ALL:
        assert c.test_id in PREDICATES, f"{c.test_id} missing predicate"


def test_every_definition_has_evidence_requirements():
    for c in ALL:
        assert c.definition.evidence_requirements, f"{c.test_id} no evidence_requirements"


def test_every_definition_has_remediation():
    for c in ALL:
        assert c.definition.remediation, f"{c.test_id} no remediation"


def test_every_definition_has_a_known_owasp_category():
    for c in ALL:
        assert c.owasp_category in OWASP_CATEGORIES, (
            f"{c.test_id} category {c.owasp_category} not in OWASP_CATEGORIES"
        )


def test_every_assertion_kind_is_registered():
    for c in ALL:
        for a in c.definition.verification_assertions:
            assert a.kind in RUNNERS, (
                f"{c.test_id} uses unregistered assertion kind {a.kind!r}"
            )


def test_every_mutation_kind_is_allowlisted():
    for c in ALL:
        for m in c.definition.request_mutations:
            assert m.kind in ALLOWED_MUTATION_KINDS, (
                f"{c.test_id} uses non-allowlisted mutation kind {m.kind!r}"
            )
        for step in c.definition.request_sequence:
            for m in step:
                assert m.kind in ALLOWED_MUTATION_KINDS, (
                    f"{c.test_id} sequence uses non-allowlisted kind {m.kind!r}"
                )


def test_every_logic_mode_is_valid():
    for c in ALL:
        assert isinstance(c.definition.assertion_logic.mode, LogicMode), (
            f"{c.test_id} bad logic mode"
        )


def test_every_definition_has_references():
    for c in ALL:
        assert c.definition.references, f"{c.test_id} no references"


def test_every_definition_has_known_limitations():
    for c in ALL:
        assert c.definition.known_limitations, f"{c.test_id} no known_limitations"


def test_every_definition_has_expected_secure_behaviour():
    for c in ALL:
        assert c.definition.expected_secure_behaviour.strip(), (
            f"{c.test_id} empty expected_secure_behaviour"
        )


def test_every_definition_has_objective():
    for c in ALL:
        assert c.definition.objective.strip(), f"{c.test_id} empty objective"


def test_all_10_owasp_categories_covered():
    found = {c.owasp_category for c in ALL}
    assert found == set(OWASP_CATEGORIES.keys()), (
        f"categories missing coverage: {set(OWASP_CATEGORIES) - found}"
    )


def test_no_duplicate_test_ids():
    ids = [c.test_id for c in ALL]
    assert len(ids) == len(set(ids)), "duplicate test_id in library"


def test_all_test_ids_are_uppercase_prefixed():
    for c in ALL:
        assert c.test_id == c.test_id.upper(), f"{c.test_id} not uppercase"
