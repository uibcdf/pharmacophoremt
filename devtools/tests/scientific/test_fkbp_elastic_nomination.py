import numpy as np

from devtools.fkbp_elastic_nomination import _directions, _nomination, _signed, _slots
from devtools.receive_fkbp_elastic_nomination import _expected


def _row(name, x, *, gap=0.006, gain=0.006, move=0.030, admissible=True):
    return dict(
        name=name,
        geometry=dict(tip_nm=[x, 0.0, 0.0], clearance_nm=gap, structural=admissible),
        motion=dict(clearance_gain_nm=gain, tip_shift_nm=move),
    )


def test_guidance_reconstructs_the_signed_clearance_response():
    probes = _signed(np.eye(3))
    target = np.array([0.3, -0.4, 0.2])
    rows = [_row(str(i), 0, gap=float(r @ target * 0.02)) for i, r in enumerate(probes)]
    directions, gradient = _directions(rows)
    np.testing.assert_allclose(gradient, target)
    np.testing.assert_allclose(directions[0], target / np.linalg.norm(target))
    np.testing.assert_allclose(directions[::2], -directions[1::2])
    np.testing.assert_allclose(np.linalg.norm(directions, axis=1), 1.0)
    assert directions.shape == (8, 3)


def test_guidance_with_unmeasured_or_zero_response_abstains():
    rows = [_row(str(i), 0) for i in range(6)]
    assert _directions(rows) == (None, [0.0, 0.0, 0.0])
    rows[1] = dict(status="clustered_out")
    assert _directions(rows) == (None, None)


def test_elastic_nomination_requires_admissibility_and_two_minimum_changes():
    rows = [
        _row("strained", 0.2, gap=0.08, admissible=False),
        _row("small-gap-change", 0.2, gap=0.06, gain=0.004),
        _row("small-tip-motion", 0.2, gap=0.04, move=0.024),
        _row("first", 0.2, gap=0.004, gain=0.005, move=0.025),
        _row("tie", 0.2, gap=0.004, gain=0.009),
    ]
    assert _nomination(rows[:3]) is None
    assert _nomination(rows)["name"] == "first"


def test_proposal_slots_apply_clearance_then_diversity_and_goal_distance():
    rows = [
        _row("insufficient", 0.010, gap=0.004),
        _row("distant", 0.120, gap=0.010),
        _row("near", 0.025, gap=0.005),
        _row("nearby", 0.026, gap=0.008),
        _row("open", 0.090, gap=0.008),
        dict(name="missing", status="clustered_out"),
    ]
    assert [p["candidate"] for p in _slots(rows)] == ["distant", "nearby", "open"]
    assert [p["candidate"] for p in _slots(rows, [0.010, 0, 0])] == [
        "near",
        "open",
        "distant",
    ]
    assert _slots(rows) == _expected(rows, None)
    assert _slots(rows, [0.010, 0, 0]) == _expected(rows, [0.010, 0, 0])
