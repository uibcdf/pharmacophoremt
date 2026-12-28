"""Analytical controls for the three partitions in devguide/pharmacophore_space.md.

These fixed, distinct roles make correspondence unique. All geometry comes
from native JSON readback. The formulas below apply only to these fixtures.
"""

from itertools import combinations, product

import numpy as np
import pytest
from scipy.cluster.vq import kmeans2
from scipy.spatial.distance import cdist

import pharmacophoremt as phmt
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.interaction_site import InteractionSite
from pharmacophoremt.interaction_site.shape import Point, Sphere, SphereAndVector


def _reopen(*sites):
    model = phmt.Pharmacophore()
    for site in sites:
        model.add_interaction_site(site)
    return phmt.io.from_json(phmt.io.as_json(model))


def _point(x_pm, role):
    return InteractionSite(Point(puw.quantity([x_pm, 25, 25], "pm")), role)


def test_complete_overlap_can_hide_different_queries():
    a = _reopen(_point(70, "hb donor"))
    b = _reopen(_point(70, ["hb donor", "hb acceptor"]))
    c = _reopen(InteractionSite(Sphere("[70,25,25] pm", "50 pm"), "hb donor"))
    for other in (b, c):
        report = phmt.compare_pharmacophores(a, other, distance_tolerance="0 pm")
        assert report["similarity"] == 1
        assert (
            report["inputs"]["pharmacophore"]["sites"]
            != report["inputs"]["other"]["sites"]
        )


def test_one_minus_overlap_can_violate_the_triangle_inequality():
    a = _point(70, "hb donor")
    c = _point(130, "hydrophobicity")
    left, both, right = _reopen(a), _reopen(a, c), _reopen(c)
    costs = [
        1 - phmt.compare_pharmacophores(x, y, distance_tolerance="0 pm")["similarity"]
        for x, y in ((left, both), (both, right), (left, right))
    ]
    assert costs == pytest.approx([1 / 3, 1 / 3, 1])
    assert costs[0] + costs[1] < costs[2]


def _pair(x_pm, reverse=False, offset_pm=0):
    sites = [
        _point(325 + offset_pm, "hydrophobicity"),
        _point(x_pm + offset_pm, "positive charge"),
    ]
    return _reopen(*(reversed(sites) if reverse else sites))


def _centers_pm(model):
    sites = sorted(model.interaction_sites, key=lambda site: site.feature_name)
    assert [site.features for site in sites] == [
        ["hydrophobicity"],
        ["positive charge"],
    ]
    return np.array([puw.get_value(s.center, to_unit="pm") for s in sites])


def _keys(centers_pm, origin_pm):
    # A complete ordered pair of typed voxels is one key per observation.
    cells = np.floor((centers_pm - origin_pm) / 100).astype(int)
    return [tuple(row.ravel()) for row in cells]


def test_radius_chain_and_unassigned_models():
    left, middle, right = (_pair(x) for x in (70, 100, 130))
    full = [
        phmt.compare_pharmacophores(a, b, distance_tolerance="40 pm")["n_matches"] == 2
        for a, b in ((left, middle), (middle, right), (left, right))
    ]
    assert full == [True, True, False]

    # With a single moving site the largest displacement is the Euclidean
    # distance between the six-component rows. The midpoint has two winners.
    queries = np.array([_centers_pm(_pair(x)).ravel() for x in (99, 100, 101, 220)])
    refs = np.array([_centers_pm(m).ravel() for m in (left, right)])
    d = cdist(queries, refs)
    np.testing.assert_allclose(d, [[29, 31], [30, 30], [31, 29], [150, 90]])
    winners = np.isclose(d, d.min(axis=1, keepdims=True), atol=1e-9, rtol=0)
    assert (winners & (d <= 40)).tolist() == [
        [True, False],
        [True, True],
        [False, True],
        [False, False],
    ]


@pytest.mark.parametrize("unit", ["nm", "pm"])
@pytest.mark.parametrize("reverse", [False, True])
def test_three_partitions_of_the_same_six_models(reverse, unit):
    with puw.context(standard_units=[unit, "ps", "radians"]):
        _compare_partitions(reverse)


def _compare_partitions(reverse):
    models = [_pair(x, reverse) for x in (60, 70, 120, 130, 80, 140)]
    centers = np.array([_centers_pm(m) for m in models])
    rows = centers.reshape(len(models), -1)
    expected = [0, 0, 1, 1, 0, 1]

    # Check all 15 possible medoid pairs on this tiny domain.
    d = cdist(rows, rows)
    totals = sorted(
        (d[:, pair].min(axis=1).sum(), pair) for pair in combinations(range(6), 2)
    )
    assert totals[0][0] < totals[1][0]
    assert totals[0][1] == (1, 3)
    distances = d[:, [1, 3]]
    assert np.all((distances <= 40).sum(axis=1) == 1)
    assert distances.argmin(axis=1).tolist() == expected

    # Include a start with both seeds in the same group and reverse the input.
    for seeds in ([0, 5], [0, 1]):
        for order in (np.arange(6), np.arange(5, -1, -1)):
            means, labels = kmeans2(
                rows[order], rows[seeds], minit="matrix", missing="raise"
            )
            np.testing.assert_allclose(means, rows[[1, 3]])
            np.testing.assert_array_equal(labels, np.array(expected)[order])

    keys = _keys(centers, 0)
    assert len(set(keys)) == 2
    assert [int(key != keys[0]) for key in keys] == expected
    shifted = _keys(centers, 50)
    assert len(set(shifted)) == 1
    # This is a two-point distance bin, independent of Cartesian grid origin.
    lengths = np.array(
        [puw.get_value(m.get_distance_matrix(), to_unit="pm")[0, 1] for m in models]
    )
    np.testing.assert_allclose(lengths, [265, 255, 205, 195, 245, 185])
    bins = np.floor(lengths / 100).astype(int)
    assert bins.tolist() == [2, 2, 2, 1, 2, 1]
    for sequence, changes in ((keys, 3), (shifted, 0), (bins, 3)):
        assert sum(a != b for a, b in zip(sequence, sequence[1:])) == changes

    adjacent = np.array([_centers_pm(_pair(x)) for x in (99, 101)])
    assert len(set(_keys(adjacent, 0))) == 2
    assert len(set(_keys(adjacent, 50))) == 1


def test_internal_distances_lose_motion_in_the_aligned_site():
    first, moved = _pair(70), _pair(70, offset_pm=100)
    np.testing.assert_allclose(
        puw.get_value(first.get_distance_matrix(), to_unit="pm"),
        puw.get_value(moved.get_distance_matrix(), to_unit="pm"),
    )
    assert len(set(_keys(np.array([_centers_pm(first), _centers_pm(moved)]), 0))) == 2
    assert (
        phmt.compare_pharmacophores(first, moved, distance_tolerance="40 pm")[
            "n_matches"
        ]
        == 0
    )


def _hypothesis(charge, exclusion_x_pm):
    # Only the charge and the position of one disjoint exclusion can change.
    model = _reopen(
        InteractionSite(
            SphereAndVector("[25,25,25] pm", "40 pm", [1, 0, 0]), "hb donor"
        ),
        InteractionSite(Sphere("[325,25,25] pm", "40 pm"), "hydrophobicity"),
        InteractionSite(Sphere("[125,225,25] pm", "40 pm"), charge),
        InteractionSite(
            Sphere(puw.quantity([exclusion_x_pm, 125, 325], "pm"), "40 pm"),
            "excluded volume",
        ),
    )
    positives = set()
    exclusions = []
    for site in model.interaction_sites:
        assert site.essential and site.weight == 1 and len(site.features) == 1
        assert puw.get_value(site.radius, to_unit="pm") == pytest.approx(40)
        center = tuple(puw.get_value(site.center, to_unit="pm"))
        if site.feature_name == "hb donor":
            np.testing.assert_allclose(
                puw.get_value(site.direction, to_unit="dimensionless"), [1, 0, 0]
            )
        else:
            assert site.shape_name == "sphere"
        if site.feature_name == "excluded volume":
            exclusions.append(center)
        else:
            positives.add((site.feature_name, center))
    assert len(positives) == 3 and len(exclusions) == 1
    return frozenset(positives), exclusions[0]


def _fixture_costs(left, right):
    # Unique roles and fixed centers. Exclusions coincide or are disjoint.
    chemical = len(left[0] ^ right[0]) / 6
    separation = np.linalg.norm(np.subtract(left[1], right[1]))
    assert separation == 0 or separation > 80
    steric = float(separation > 0)
    return chemical, steric, (chemical + steric) / 2


@pytest.fixture(scope="module")
def patterns():
    return tuple(
        _hypothesis(role, x)
        for role, x in product(("positive charge", "negative charge"), (25, 225))
    )


def _observation_costs(a, b):
    costs = np.array([[_fixture_costs(p, q) for q in b] for p in a])
    return np.maximum(costs.min(axis=0).max(axis=0), costs.min(axis=1).max(axis=0))


def _grid_pattern(positives, exclusion):
    def voxel(center):
        return tuple(np.floor(np.array(center) / 100).astype(int))

    return frozenset((role, voxel(x)) for role, x in positives), voxel(exclusion)


def test_complete_alternatives_preserve_which_features_coexist(patterns):
    p00, p01, p10, p11 = patterns
    assert _fixture_costs(p00, p00) == (0, 0, 0)
    assert _fixture_costs(p00, p01) == (0, 1, 1 / 2)
    assert _fixture_costs(p00, p10) == (1 / 3, 0, 1 / 6)
    assert _fixture_costs(p00, p11) == (1 / 3, 1, 2 / 3)

    a, b = (p00, p11), (p01, p10)
    np.testing.assert_allclose(_observation_costs(a, b), [0, 0, 1 / 6])

    # Keep each charge and its exclusion together in one typed voxel key.
    observations = [a, b, (p11, p00, p00), (p10, p01)]
    grids = [{_grid_pattern(*p) for p in h} for h in observations]
    assert grids[0].isdisjoint(grids[1])
    assert grids[2:] == grids[:2]
    # Pooling marginal channels loses the pairing even at full resolution.
    for first, second in ((a, b), grids[:2]):
        for part in (0, 1):
            assert {p[part] for p in first} == {p[part] for p in second}

    # A small fixed dictionary of complete patterns retains that pairing.
    rows = np.array([[float(p in h) for p in patterns] for h in observations])
    assert rows[:2].tolist() == [[1, 0, 0, 1], [0, 1, 1, 0]]
    _, labels = kmeans2(rows, rows[:2], minit="matrix", missing="raise")
    assert labels.tolist() == [0, 1, 0, 1]
    # Compression to one centroid invents an unobserved vector.
    mean, _ = kmeans2(rows, rows[:1], minit="matrix", missing="raise")
    np.testing.assert_allclose(mean, [[0.5, 0.5, 0.5, 0.5]])
    assert not (rows == mean).all(axis=1).any()


def test_resolution_by_method_and_view(patterns):
    p00, p01, p10, p11 = patterns
    # The three expected entries mean chemical, steric and joint separation.
    controls = [
        ((p00,), (p01,), [False, True, True]),
        ((p00,), (p10,), [True, False, True]),
        ((p00,), (p11,), [True, True, True]),
        ((p00, p11), (p01, p10), [False, False, True]),
    ]
    views = (lambda p: p[0], lambda p: p[1], lambda p: p)
    for a, b, expected in controls:
        assert (_observation_costs(a, b) > 1 / 12).tolist() == expected
        for project, separates in zip(views, expected, strict=True):
            keys = [{project(_grid_pattern(*p)) for p in h} for h in (a, b)]
            assert (keys[0] != keys[1]) == separates

            # Never force two clusters when the projected inputs coincide.
            vocabulary = list(dict.fromkeys(map(project, patterns)))
            signatures = [set(map(project, h)) for h in (a, b)]
            rows = np.array([[float(x in h) for x in vocabulary] for h in signatures])
            assert (not np.array_equal(*rows)) == separates
