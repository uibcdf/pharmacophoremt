import numpy as np

from devtools.fkbp_protection_reserve import _choose_pairs
from devtools.fkbp_target_guidance import _rank, _search


def test_reserve_excludes_starts_close_to_a_previous_pair():
    starts = [12, 50, 150, 250, 350]
    margins = np.full((352, 1), -0.01)
    margins[np.asarray(starts) + 1] = 0.01
    tips = np.zeros((len(margins), 1, 3))
    labels = np.zeros(len(margins), dtype=int)
    nearest = np.zeros_like(margins, dtype=int)
    keys = [(1, "ASP", "OD1")]
    origins, eligible, selected = _choose_pairs(
        margins, tips, labels, nearest, keys, excluded=(150,)
    )
    np.testing.assert_array_equal(origins, starts)
    np.testing.assert_array_equal(eligible, [12, 50, 250, 350])
    assert selected == [12, 250]


def test_guided_probes_realize_two_bounded_batches_and_approach_the_goal():
    calls = []

    def geometry(point):
        return dict(
            status="measured",
            tip_nm=point[:3],
            structural=True,
            clearance_nm=point[3] - 0.04,
        )

    def evaluate(point):
        calls.append(point.copy())
        return geometry(point)

    goal = np.array([0.21, -0.16, 0.13])
    _search(evaluate, geometry(np.zeros(5)), goal)
    points = np.array(calls)
    assert points.shape == (24, 5)
    np.testing.assert_allclose(points[0:10:2], -points[1:10:2])
    assert np.max(np.abs(points)) <= np.pi / 3
    assert points[22, 3] > 0.04
    assert np.linalg.norm(points[22, :3] - goal) < 0.003


def test_ranking_orders_by_admissibility_clearance_distance_and_input_order():
    def measured(x, clearance, structural=True):
        return dict(
            geometry=dict(
                status="measured",
                tip_nm=[x, 0, 0],
                structural=structural,
                clearance_nm=clearance,
            )
        )

    rows = {
        "obstructed": measured(0, -0.01),
        "far": measured(0.10, 0.02),
        "close": measured(0.01, 0.01),
        "tied": measured(-0.01, 0.02),
        "inadmissible": measured(0, 0.01, structural=False),
        "unmeasured": dict(geometry=dict(status="invalid_donor_geometry")),
    }
    assert _rank(rows, np.zeros(3), slots=7) == [
        "close",
        "tied",
        "far",
        "obstructed",
        "inadmissible",
        "unmeasured",
        None,
    ]
