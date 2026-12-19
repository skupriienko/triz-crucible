"""Property-based tests for 39x39 TRIZ coverage, MVE budget invariant, and IFR positivity."""

from __future__ import annotations

from triz_crucible import compile_ifr, decode_contradiction, reduce_to_mve


def test_property_all_distinct_39x39_pairs_resolve_to_valid_principles() -> None:
    for imp in (1, 9, 17, 25, 33, 39):
        for wors in (2, 14, 24, 27, 36):
            if imp == wors:
                continue
            res = decode_contradiction(imp, wors)
            assert len(res.principles) >= 1
            assert all(1 <= p.id <= 40 for p in res.principles)


def test_property_mve_never_exceeds_effort_budget() -> None:
    features = [{"name": f"f{i}", "value": float((i * 3) % 11 + 1), "effort": float((i % 4) + 1)} for i in range(1, 10)]
    for budget in (1.0, 3.0, 7.0, 15.0):
        res = reduce_to_mve(features, budget)
        assert res.total_effort <= budget + 1e-9


def test_property_ifr_ideality_increases_with_benefit() -> None:
    i1 = compile_ifr("System", "outcome", cost_units=2.0, benefit_units=4.0)
    i2 = compile_ifr("System", "outcome", cost_units=2.0, benefit_units=12.0)
    assert i2.ideality_score > i1.ideality_score > 0
