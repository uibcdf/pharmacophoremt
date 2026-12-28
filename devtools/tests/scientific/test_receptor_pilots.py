"""Offline controls for the two receptor pilots. External archives are optional."""

import csv
from itertools import product
from pathlib import Path

import numpy as np
import pytest

from devtools import compare_5x72_filter as saved
from devtools import compare_receptor_geometry as geometry
from phmt_test_support.absence_inputs import system

_EVIDENCE = Path(__file__).resolve().parents[3] / "devguide/evidence"


def test_site_maps_names_independently_of_storage_and_checks_hydrogens(monkeypatch):
    keys = geometry._KEYS[::-1] + [(i, g, "H") for i, g in geometry._SITE.items()]
    hydrogen = [35, 36, 37, 38, 39]

    def read(source, **options):
        if options.get("bonded_atoms"):
            return [[h] for h in hydrogen]
        ids, groups, names = zip(*keys, strict=True)
        return ids, groups, names, [name[0] for name in names]

    monkeypatch.setattr(geometry.msm, "get", read)
    indices, pairs = geometry._site(None)
    assert indices == list(reversed(range(35)))
    assert pairs == [[34, 35], [26, 36], [19, 37], [14, 38], [7, 39]]
    hydrogen[0] = 36
    with pytest.raises(ValueError, match="Unmapped"):
        geometry._site(None)
    keys.append(keys[0])
    with pytest.raises(ValueError, match="Ambiguous"):
        geometry._site(None)
    keys.pop()
    keys.pop(0)
    with pytest.raises(ValueError, match="Missing"):
        geometry._site(None)


def test_distance_change_counts_centers_once_and_keeps_the_pair_and_sign():
    baseline = np.ones((5, 35))
    shifted = baseline.copy()
    shifted[2, 0:2] = [0.10, 0.11]
    shifted[3, 2] = 0.12
    delta = geometry._changes(shifted, baseline)
    assert delta["blocked_centers"] == 1
    assert delta["probe"] == "ALA99"
    assert delta["exclusion"] == "LEU84-N"
    assert float(delta["signed_change_nm"]) == -0.9
    assert float(delta["max_change_nm"]) == 0.9
    assert geometry._changes(baseline, baseline)["probe"] == ""


def test_static_reference_is_not_the_first_file_and_md_steps_are_not_indices():
    with (_EVIDENCE / "flexible_receptors_20261227.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 7
    static, *samples = rows[:4]
    assert static["source_id"].endswith("/0")
    assert [r["source_id"].split("/")[-1] for r in samples] == list("123")
    assert {r["structure_index"] for r in rows[:4]} == {"0"}
    assert {r["chemistry"] for r in rows[:4]} == {"recognized"}
    assert [
        (r["structure_index"], r["source_id"], float(r["time_ps"])) for r in rows[4:]
    ] == [("0", "0", 0), ("1", "10", 0.01), ("2", "20", 0.02)]
    assert {r["chemistry"] for r in rows[4:]} == {"manual_geometry"}
    assert [float(r["max_change_nm"]) for r in rows] == pytest.approx(
        [0, 0.004641725, 0.008388894, 0.005549830, 0, 0.000978107, 0.002573502],
        abs=1e-9,
        rel=0,
    )


@pytest.mark.parametrize("order", ["native", "first_fixed"])
def test_heavy_order_discards_only_the_written_hydrogen(order):
    atoms = [
        7,
        8,
        9,
        10,
        11,
        12,
        13,
        14,
        15,
        16,
        17,
        29,
        6,
        0,
        1,
        2,
        3,
        4,
        5,
        18,
        19,
        20,
        21,
        22,
        23,
    ]
    if order == "first_fixed":
        atoms[1:12] = [29, 17, 16, 15, 14, 13, 12, 11, 10, 9, 8]
    control = dict(
        pdbqt_to_source_atom_indices=atoms,
        heavy_pdbqt_indices=[i for i, a in enumerate(atoms) if a != 29],
        heavy_pdbqt_to_reference_atom_indices=[a for a in atoms if a != 29],
    )
    assert list(np.array(atoms)[saved._map(control, order)]) == list(range(24))
    atoms[0], atoms[1] = atoms[1], atoms[0]
    with pytest.raises(ValueError, match="mapping"):
        saved._map(control, order)


def test_sphere_orientation_and_companion_veto_have_distinct_decisions(tmp_path):
    # Three independent hexagons. Only the middle one is near the query.
    xyz = np.zeros((24, 3))
    xyz[:, 0] = np.arange(24) + 5
    angles = np.arange(6) * np.pi / 3
    for offset, ring in zip((-2, 0, 2), saved._RINGS, strict=True):
        xyz[ring, 0] = offset + 0.14 * np.cos(angles)
        xyz[ring, 1] = 0.14 * np.sin(angles)
    ligand = system("F.c1ccccc1.C.N.c1ccccc1.C.O.N.c1ccccc1", xyz)
    exclusions = np.full((24, 3), 20.0)
    exclusions[0] = xyz[9]
    evaluators, anchor = saved._queries(ligand, xyz, exclusions, tmp_path)
    for tilt, expected in [(False, [True, True, False]), (True, [True, False, False])]:
        placed = xyz[:, [0, 2, 1]] if tilt else xyz
        saved._place(ligand, placed)
        reports = [
            ev.evaluate(ligand, pose_id="hexagons") for ev in evaluators.values()
        ]
        assert [
            saved._check(anchor, placed, rule, report)
            for rule, report in zip(saved._RULES, reports, strict=True)
        ] == expected
        reports[-1]["excluded_volume_clashes"] = []
        with pytest.raises(ValueError, match="disagrees"):
            saved._check(anchor, placed, "occupied_disk", reports[-1])


def test_5x72_ledger_preserves_every_search_and_abstention():
    with (_EVIDENCE / "5x72_first_match_20261227.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 24
    assert {
        (row["ligand"], row["order"], row["seed"], row["effort"]) for row in rows
    } == set(
        product(
            ["p59", "p69"], ["native", "first_fixed"], ["7", "42", "2026"], ["1", "8"]
        )
    )
    assert sum(int(r["poses"]) for r in rows) == 99
    assert not any("1" in r["recovered_ranks"].split() for r in rows)
    assert sum(bool(r["recovered_ranks"]) for r in rows) == 7
    for ligand, counts in [("p59", [10, 10, 10]), ("p69", [11, 6, 6])]:
        jobs = [r for r in rows if r["ligand"] == ligand]
        assert [sum(bool(r[k]) for r in jobs) for k in saved._RULES] == counts
        assert all(r["disk"] == r["occupied_disk"] for r in jobs)
        for rule in saved._RULES:
            assert all(1 <= int(r[rule]) <= int(r["poses"]) for r in jobs if r[rule])
            recovered = [
                int(r[rule]) for r in jobs if r[rule] in r["recovered_ranks"].split()
            ]
            assert sorted(recovered) == ([3] + [4] * 6 if ligand == "p59" else [])
