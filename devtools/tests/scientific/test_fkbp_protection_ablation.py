"""Controls for source-only protection, reserved pairs and frozen ranking."""

import json
from pathlib import Path

import numpy as np

from devtools.fkbp_protection_ablation import _active, _choose, _protections
from devtools.fkbp_protection_reserve import _choose_pairs
from devtools.tests.scientific._cookbook import replay
from devtools.verify_fkbp_protection_ablation import _rank

_ROOT = Path(__file__).resolve().parents[3]


def test_blocker_group_depends_only_on_the_blocked_structure():
    mapping = dict(
        keys=[
            (26, "TYR", "OH"),
            (26, "TYR", "HH"),
            (37, "ASP", "CG"),
            (37, "ASP", "OD1"),
            (37, "ASP", "OD2"),
            (38, "ALA", "CA"),
        ],
        anchors=[5],
        pairs=np.array([[0, 1]]),
    )
    assert (
        _protections(mapping, 3)
        == _protections(mapping, 4)
        == dict(A=[5], B=[2, 3, 4], D=[0, 1])
    )
    np.testing.assert_array_equal(
        _active(np.arange(5), _protections(mapping, 3), "AD"), [2, 3, 4]
    )


def test_pair_selection_uses_the_declared_spacing_and_asp_identity():
    n = 450
    m = np.zeros((n, 1))
    p = np.zeros((n, 1, 3))
    labs = np.zeros(n, dtype=int)
    near = np.zeros((n, 1), dtype=int)
    keys = [(37, "ASP", "OD1"), (42, "GLY", "O")]
    for i in (4, 40, 120, 300):
        m[i : i + 2, 0] = [-0.01, 0.02]
        p[i + 1, 0, 0] = 0.04
    near[120, 0] = 1
    labs[41] = -2
    origins, candidates, picked = _choose_pairs(m, p, labs, near, keys)
    np.testing.assert_array_equal(origins, [4, 40, 120, 300])
    np.testing.assert_array_equal(candidates, [4, 300])
    assert picked == [4, 300]


def test_ranking_prefers_fewer_changed_atoms_then_fewer_groups_and_name():
    tally = dict(
        none=dict(blocked=6, open=5),
        A=dict(blocked=6, open=6),
        AD=dict(blocked=6, open=6),
        D=dict(blocked=6, open=6),
    )
    frozen = dict(none=0, A=15, AD=12, D=12)
    assert _choose(tally, frozen, 6) == "D"
    ready = {p: {s: dict(joint=n) for s, n in r.items()} for p, r in tally.items()}
    assert _rank(ready, frozen, 6) == "D"
    tally["A"]["open"] = 5
    tally["D"]["open"] = 5
    tally["AD"]["open"] = 5
    assert _choose(tally, frozen, 6) is None


def test_eight_reserved_pairs_cover_four_strata_with_no_shared_indices():
    data = json.loads(
        (_ROOT / "devguide/evidence/fkbp_protection_reserve_20270101.json").read_text()
    )
    assert len(data) == 4
    for s in data.values():
        a, b = s["cases"].values()
        assert len(set(a["indices"] + b["indices"])) == 4
        assert abs(a["times_ps"][0] - b["times_ps"][0]) >= 1000


def test_tutorial_determines_policy_before_reserve_and_retains_slots():
    scope = replay("fkbp_protection_ablation.ipynb")
    result = scope["data"]
    assert scope["choose"](result["development_summary"], 6) == "BD"
    assert set(result["reserve_summary"]) == {"BD", "ABD"}
    assert result["candidates"]["slots"] == 24
    assert result["reserve"]["counts"]["BD"] == {"blocked": 7, "open": 6}
    assert result["reserve"]["counts"]["ABD"] == {"blocked": 8, "open": 8}
    assert result["candidates"]["before"]["matches"] == [0, 0, 2]
    assert result["candidates"]["after"]["measured"] == 0
    for case in result["proposal_records"].values():
        for slot in case["slots"]:
            if not result["reserve"]["eligible"]:
                assert "refined" not in slot
    scope["plt"].close(scope["fig"])
