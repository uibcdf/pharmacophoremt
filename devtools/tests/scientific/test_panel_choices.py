"""Check overlap, blind limits and loss accounting without the producer archive."""

import json
from collections import Counter
from itertools import product

import networkx as nx
import pytest

from devtools.blind_redocking import _evaluate, _sha
from devtools.panel_choices import (
    _CHOICES,
    _DECISION,
    _bounds,
    _masks,
    _release,
    _results,
)
from devtools.panel_overlap import _comparison, _shell, _skeleton


def test_trimmed_graph_keeps_linker_and_discards_terminal_substituent():
    graph = nx.Graph(
        [(0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (4, 5), (5, 6), (6, 4), (6, 7)]
    )
    nx.set_node_attributes(graph, "C", "element")
    trimmed = _skeleton(graph, {"C": 8})
    assert set(trimmed) == set(range(7))
    other = nx.relabel_nodes(trimmed, lambda n: n + 2)
    result = _comparison(trimmed, None, other, Counter())
    assert result["same_skeleton"] and result["shared_cycle_sizes"] == [3]
    assert result["common_pairs"] is None
    assert not _comparison(nx.Graph(), None, nx.Graph(), Counter())["same_skeleton"]
    with pytest.raises(ValueError, match="inventory|connectivity"):
        _skeleton(graph, {"C": 7})


def test_pair_bins_and_shell_cutoff():
    donors = [
        ("N", [0, 0, 0]),
        ("O", [0, 8, 0]),
        ("N", [0, 8.01, 0]),
        ("N", [0, 5.4, 0]),
    ]
    pairs = _shell(donors, [0, 0, 0])
    assert pairs == {("NO", 8): 1, ("NN", 5): 1, ("NO", 2): 1}
    result = _comparison(
        nx.cycle_graph(5), pairs, nx.cycle_graph(6), Counter({("NO", 2): 2})
    )
    assert result["common_pairs"] == 1 and result["union_pairs"] == 4
    assert not result["same_skeleton"]


def test_all_pair_mask_uses_degrees_distance_and_center():
    row = dict(
        unit="angstrom",
        donors=[dict(xyz=[[0, 0, 0], [1, 0, 0]])],
        box_center=[0, 0, 0],
        elements=["O"],
        poses=[
            dict(xyz=[v]) for v in ([2.5, 0, 0], [3.5, 0, 0], [-3, 0, 0], [4.01, 0, 0])
        ],
    )
    assert _masks(row) == [(True, True), (True, True), (True, False), (False, False)]
    row["elements"] = ["N"]
    assert not any(hit for _, hit in _masks(row))


def _synthetic():
    choices = []
    for i, k in enumerate([1, 2, 0]):
        choices.append(
            dict(
                search_id=str(i),
                status="returned",
                heavy_ids=["O"],
                poses=[dict(pose_id=f"p{j}", rank=j) for j in (1, 2)],
                choices=dict(first=1, center=1, directional=k),
            )
        )
    choices.append(dict(search_id="3", status="unavailable", poses=[], choices=None))
    return choices


def _artificial_reference(choices, flags):
    values = iter(flags)
    return dict(
        slots=[
            dict(
                search_id=c["search_id"],
                status=c["status"],
                heavy_ids=c.get("heavy_ids"),
                poses=[
                    dict(**p, rmsd_angstrom=2 if next(values) else 3)
                    for p in c["poses"]
                ],
            )
            for c in choices
        ]
    )


def test_blind_limits_equal_extrema_over_every_artificial_outcome():
    rows = _synthetic()
    limits = _bounds(rows)
    assert limits["different_filters"] == 2
    directional = limits["limits"]["directional"]
    observed = []
    for flags in product((False, True), repeat=6):
        result = _evaluate(rows, _artificial_reference(rows, flags))
        rule = Counter(result["rules"]["directional"])
        observed.append(rule["gain"] - rule["loss"] - rule["abstain_loss"])
    assert (
        (min(observed), max(observed))
        == (directional["net_min"], directional["net_max"])
        == (-2, 1)
    )


def test_unmeasured_pose_and_missing_return_are_distinct():
    rows = _synthetic()
    ledger = _artificial_reference(rows, [True, True, False, True, True, False])
    ledger["slots"][0]["poses"][1]["rmsd_angstrom"] = None
    slots = [dict(search_id=str(i), key="A" if i < 2 else "B") for i in range(4)]
    report = _results(slots, dict(slots=rows), _evaluate(rows, ledger))
    assert report["denominators"]["counts"] == {
        "missing_measurement": 1,
        "measured": 2,
        "unavailable": 1,
    }
    assert report["by_target"]["A"]["rules"]["directional"] == {
        "gain": 1,
        "unavailable": 1,
    }
    assert report["by_target"]["B"]["rules"]["directional"] == {
        "abstain_loss": 1,
        "unavailable": 1,
    }


def test_unpublished_reference_digest_fails_before_parsing(tmp_path):
    path = tmp_path / "ref"
    path.write_bytes(b"invalid")
    with pytest.raises(ValueError, match="digest"):
        _release(None, None, path, "0" * 64)


def test_recorded_commitment_and_bounds():
    assert _sha(_CHOICES) == _DECISION
    saved = json.loads((_CHOICES.parent / "blind_limits_20261231.json").read_bytes())
    actual = _bounds(json.loads(_CHOICES.read_bytes())["slots"])
    assert actual == saved["all"]
    assert actual["limits"]["directional"] == actual["limits"]["center"]
    assert actual["limits"]["center"]["net_min"] == -3
    assert actual["limits"]["center"]["net_max"] == 0
    assert actual["status"] == {"returned": 9, "unavailable": 9}


def test_delivered_counts_are_paired_and_within_blind_limits():
    data = json.loads((_CHOICES.parent / "blind_outcomes_20261231.json").read_bytes())
    frozen = json.loads((_CHOICES.parent / "blind_limits_20261231.json").read_bytes())
    assert {k: data[k] for k in frozen} == frozen
    assert (
        data["reference_sha256"]
        == "d5d6d71f87a859496442b1fb0969f45503c9845e1d74df9842710b37ed147d61"
    )
    comparison = data["comparison"]
    assert comparison["opportunities"] == {
        "first_safe": 2,
        "first_at_risk": 3,
        "none": 4,
        "unavailable": 9,
    }
    assert data["denominators"]["measured"] == 9
    assert data["denominators"]["submitted"] == 18
    assert comparison["rules"]["first"] == dict(retained=5, wrong=4, unavailable=9)
    for rule in ("center", "directional"):
        assert comparison["rules"][rule] == dict(
            retained=5, abstain=3, wrong=1, unavailable=9
        )
    for rule, tally in comparison["rules"].items():
        counts = sum(
            (Counter(t["rules"][rule]) for t in data["by_target"].values()), Counter()
        )
        assert dict(counts) == tally
        bounds = frozen["all"]["limits"][rule]
        net = counts["gain"] - counts["loss"] - counts["abstain_loss"]
        assert bounds["net_min"] <= net <= bounds["net_max"]
