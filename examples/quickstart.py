"""Quickstart example for triz-crucible."""

from triz_crucible import (
    SeparationAxis,
    compile_ifr,
    decode_contradiction,
    reduce_to_mve,
    verify_atlas_links,
)

res = decode_contradiction(9, 27, separation_axis=SeparationAxis.TIME)
assert res.principles  # noqa: S101

ifr = compile_ifr("cache", "zero stale reads", harm_count=1, cost_units=2.0, benefit_units=12.0)
assert ifr.ideality_score > 0  # noqa: S101

mve = reduce_to_mve([{"name": "core", "effort": 2.0, "value": 10.0}], effort_budget=3.0)
assert "core" in mve.selected_features  # noqa: S101

atlas = verify_atlas_links([1, 2], ["mod_a"], {"mod_a": [1, 2]})
assert atlas.traceable is True  # noqa: S101
print("triz-crucible quickstart OK:", res.principles[0].name)
