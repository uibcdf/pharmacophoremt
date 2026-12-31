"""Independent count oracle for the scrambled synthetic observations (#202)."""

import json
from hashlib import sha256
from importlib.util import find_spec
from pathlib import Path

import numpy as np
import pytest

from devtools.pharmacophore_state_trajectory import (
    _DATA,
    _assign,
    _labels,
    _read_model,
    _replay,
)
from devtools.tests.scientific._cookbook import replay
from pharmacophoremt import pyunitwizard as puw

_EVIDENCE = Path(__file__).resolve().parents[3] / "devguide/evidence"

_RECORD = json.loads(
    (_EVIDENCE / "pharmacophore_state_trajectory_20261231.json").read_text()
)
_ORACLE = {"birch": ["001100110"], "elm": ["000101110"], "oak": ["011-00", "101"]}


def _check_counts(graph, strings, n):
    assert graph["observations"] == ["".join(strings).count(str(i)) for i in range(n)]
    for lag, key in enumerate(("one", "two"), start=1):
        expected = np.zeros((n, n), int)
        for text in strings:
            for start in range(len(text) - lag):
                window = text[start : start + lag + 1]
                if "-" not in window:
                    expected[int(window[0]), int(window[-1])] += 1
        assert graph[key]["counts"] == expected.tolist()
        assert graph[key]["origins"] == expected.sum(axis=1).tolist()


def test_series_and_provider_counts():
    assert _RECORD["input_sha256"] == sha256(_DATA.read_bytes()).hexdigest()
    data = json.loads(_DATA.read_text())
    traces = _labels(data)
    assert traces == _RECORD["traces"]
    separation = dict(
        exclusion={"steric", "joint"},
        charge={"chemical", "joint"},
        both={"chemical", "steric", "joint"},
        crossed={"joint"},
    )
    assert len(traces) == 12
    used = []
    for k, row in traces.items():
        case, series = k.split("/")
        used.extend(i for block in row["ids"] for i in block)
        assert len(row["labels"]) == 9
        for method, replicas in row["labels"].items():
            distinguish = method.split("/")[0] in separation[case]
            expected = [
                [
                    "failed"
                    if s == "-"
                    else int(s)
                    if distinguish
                    else "indistinguishable"
                    for s in seq
                ]
                for seq in _ORACLE[series]
            ]
            assert replicas == expected
        _check_counts(_RECORD["graphs"][series], _ORACLE[series], 2)
    assert sorted(used) == sorted({r["id"] for r in data["observations"]})
    if find_spec("metabasis") is not None:
        assert _replay() == _RECORD


def test_boundaries_and_lost_exits():
    controls = _RECORD["controls"]
    _check_counts(controls["continued"], _ORACLE["oak"], 2)
    _check_counts(controls["restart"], ["01", "1-00", "101"], 2)
    _check_counts(controls["singleton"], ["1"], 3)
    _check_counts(controls["complete"], ["00211"], 3)
    _check_counts(controls["masked"], ["00-11"], 3)
    assert _RECORD["mask_reason"] == "C outside vocabulary"
    assert controls["continued"] == _RECORD["graphs"]["oak"]


def test_invariant_to_protein_labels_order_units_and_rigid_motion():
    data = json.loads(_DATA.read_text())
    rotation = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]])
    shift = np.array([110, -240, 30])
    data["observations"].reverse()
    for i, row in enumerate(data["observations"]):
        row["unrelated_protein_cluster"] = i % 7
        row["models"] = row["models"][::-1] * 2
    for record in data["models"].values():
        assert record["units"]["length"] == "nm"
        # Native JSON is canonical in nm under both runtime policies.
        record["interaction_sites"].reverse()
        for site in record["interaction_sites"]:
            shape = site["shape"]
            shape["center"] = (rotation @ shape["center"] + shift / 1000).tolist()
            if "direction" in shape:
                shape["direction"] = (rotation @ shape["direction"]).tolist()
    with puw.context(
        standard_units=["angstrom", "ps", "radians", "K", "kJ/mol", "kJ/mol/nm", "1/ps"]
    ):
        assert _labels(data, (rotation, shift)) == _RECORD["traces"]
    data["observations"].remove(
        next(row for row in data["observations"] if row["time"] == 1)
    )
    with pytest.raises(ValueError, match="one record"):
        _labels(data, (rotation, shift))


def test_unseen_tie_empty_and_failed_are_distinct():
    data = json.loads(_DATA.read_text())

    def lookup(key):
        return frozenset({_read_model(data["models"][key])})

    a, b = [lookup(keys[0]) for keys in data["prototypes"]["exclusion"]]
    c, d = [lookup(keys[0]) for keys in data["prototypes"]["both"]]
    assert c == a
    assert _assign(d, [a, b], "joint", "epsilon", 1 / 12) == "unseen"
    tied = a | b
    assert _assign(tied, [a, b], "joint", "epsilon", 0.5) == "tie"
    record = next(iter(data["models"].values()))
    record["interaction_sites"] = []
    assert _read_model(record) is None
    assert _assign(frozenset(), [a, b], "joint", "epsilon", 1 / 12) == "empty"
    assert _assign(None, [a, b], "joint", "epsilon", 1 / 12) == "failed"


def test_worked_example():
    replay("pharmacophore_state_trajectory.ipynb")
