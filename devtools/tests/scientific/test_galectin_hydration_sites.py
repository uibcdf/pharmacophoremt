"""Replay the Gal3 hydration lesson and rebuild frozen maps from their fitting subset."""

import hashlib
from pathlib import Path

import numpy as np
import pytest
from scipy.spatial.distance import cdist

from devtools.galectin_hydration_sites import (
    _assign,
    _classify,
    _fit_maps,
    _medoids,
    _peaks,
    _select,
    _support,
    _through,
)
from devtools.tests.scientific._cookbook import replay


@pytest.fixture(scope="module")
def example(tmp_path_factory):
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(Path(__file__).resolve().parents[3] / "docs/content/cookbook")
        patch.setenv("MPLBACKEND", "Agg")
        patch.setenv("MPLCONFIGDIR", str(tmp_path_factory.mktemp("galectin-sites")))
        yield replay("galectin_hydration_sites.ipynb")


def test_missing_positions_cannot_define_a_negative_site():
    for fitting in (np.zeros((20, 7164, 3)), np.full((21, 7164, 3), np.nan)):
        with pytest.raises(ValueError, match="complete fitting subset"):
            _fit_maps(np.zeros((1, 3)), fitting)


def test_assignment_includes_the_boundary_and_withholds_both_kinds_of_conflict():
    d = np.array(
        [
            [0.12, 1, 1, 1, 1],
            [0.1, 1, 1, 1, 1],
            [1, 0.1, 0.1, 1, 1],
            [1, 1, 1, 0.12, 1],
            [1, 1, 1, 1, 0.13],
        ]
    )
    values, hits = _assign(d, 0.12)
    assert values == [None, None, None, 2284, -1]
    assert np.flatnonzero(~hits.any(axis=0)).tolist() == [4]
    frames = [[2275]] * 29 + [[2275], [2278], [-1], [None]]
    assert _classify(frames, 2275) == (0, ["same", "other", "empty", "ambiguous"])
    assert _classify(frames, 2278) == (None, [])


def test_support_counts_distinct_frames_and_unique_occupants():
    paths = [
        [[19261, 19262, 2249], [496, 507, 19261]],
        [[19261, 19262, 2249], [497, 509, 19261]],
        [[19261, 19262, 2249], [8929, 8930, 19261], [1104, 1115, 8929]],
    ]
    contacts = [_through(paths)] * 41
    frames = [[19261]] * 21 + [[None], [-1], [19261], [8929]] + [[2275]] * 16
    assert _support(frames, contacts) == [[19, 18, 1, 2, 2]]
    # Repeated waters in one observation cannot substitute for five fitting times.
    candidates = np.array([[0.0, 0, 0], [0.1, 0, 0], [0.2, 0, 0]])
    points = np.repeat(candidates, 5, axis=0)
    assert not _select(candidates, candidates, points, np.zeros(15, dtype=int))[1]
    centers, _ = _select(candidates, candidates, points, np.tile(np.arange(5), 3))
    np.testing.assert_array_equal(centers, candidates[[0, 2]])


def test_projection_files_and_unassigned_anchor(example):
    for item, digest in [
        (
            "galectin_hydration_sites_20261228.json",
            "8dbab39309c37f5a6ad3b93e354ced1ccd81d2ca2f0aa955ad92d68d679865aa",
        ),
        (
            "galectin_water_positions_20261228.npz",
            "33c4397f8f249f105e4c14cdcaa6ef05ca3ee8abcd62e440dd2ab0cc6ba59130",
        ),
    ]:
        assert (
            hashlib.sha256((example["folder"] / item).read_bytes()).hexdigest()
            == digest
        )
    assert example["assignments"] == ["unassigned"] * 24
    assert example["neighbors"][29:33] == [[19261]] * 4
    assert example["bridge"][29:33].tolist() == [True, False, False, True]
    np.testing.assert_allclose(
        example["delta"][29:33], [0, 0.035597, 0.0440145, 0.0346229], atol=1e-7
    )
    assert example["coverage"](example["primary"]["Grid"], 0.14) == (
        282,
        4,
        "unassigned",
    )
    assert example["coverage"](example["primary"]["Clusters"], 0.14) == (
        245,
        8,
        "unassigned",
    )


@pytest.mark.parametrize("name,count", [("local", 362), ("all", 356)])
def test_centers_rebuild_without_later_frames_or_contact_labels(example, name, count):
    time, _, xyz, ligand = example["positions"](name)
    use = (time < 21) & (cdist(xyz, ligand).min(axis=1) <= 0.45)
    points = xyz[use]
    assert len(points) == count
    for tag, model in example["sites"]["fits"][name]["maps"].items():
        kind, parameter = tag.split("_")
        candidates = (
            _peaks(points, ligand.mean(axis=0), float(parameter))
            if kind == "grid"
            else _medoids(points, float(parameter))
        )
        centers, stats = _select(candidates, ligand, points, time[use])
        np.testing.assert_array_equal(centers, model["centers_nm"])
        assert stats == model["stats"]
        assert all(
            len(s["fit_frames"]) >= 5 and max(s["fit_frames"]) < 21 for s in stats
        )


def test_alternative_water_and_map_specific_occupancy(example):
    for method, site, earlier, expected in (
        ("Grid", 1, -1, [20, 17, 0, 9, 9]),
        ("Clusters", 4, 8926, [20, 18, 0, 10, 10]),
    ):
        trial = example["primary"][method]["trials"]["0.12"]
        assert trial["frames"][26][site] == earlier
        assert trial["frames"][30][site] == 8926
        assert trial["test_support"][site] == expected
        assert trial["anchor"] is None and trial["event"] == []
        assert all(t[2] == 0 for t in trial["test_support"])
    row = example["trace"]["frames"][30]
    assert example["alternative"] in row["paths"]
    assert example["path"] not in row["paths"]
