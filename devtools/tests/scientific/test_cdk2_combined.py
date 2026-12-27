"""Analytical controls for combined turns and center displacement on CDK2."""

from hashlib import sha256

import numpy as np
import pytest

from devtools import compare_cdk2_combined as study
from pharmacophoremt import pyunitwizard as puw


def _read(record, field="rmsd"):
    return study.prior._read_length(record, field)


def _angle(result):
    q = puw.QuantityRecord.from_dict(result["angle"]).to_quantity(
        field="angle", unit="radian"
    )
    return puw.get_value(q, to_unit="radian")


def _rmsd(x, ref):
    return np.linalg.norm(x - ref, axis=(-2, -1)) / np.sqrt(len(ref))


def test_coupled_motion_reaches_a_pose_inaccessible_to_either_motion_alone():
    # A 90 degree in-plane turn and a 3 A displacement along a tilted normal.
    axis = np.array([1.0, 2.0, 2.0]) / 3
    u = np.array([0.0, 1.0, -1.0]) / np.sqrt(2)
    v = np.cross(axis, u)
    center = np.array([7.0, -1.0, 13.0])
    before = np.array([3 * u, 4 * v, -3 * u - 4 * v, 6 * u + axis])
    after = np.array([3 * v, -4 * u, -3 * v + 4 * u, 6 * v + axis])
    xyz = (before + center)[None]
    maps = [[0, 1, 2], [1, 2, 0]]
    expected = after + center + 3 * axis
    target = expected[maps[1]]
    observed = _rmsd(xyz[:, maps], target).min(1)
    assert observed[0] > 3.0
    with puw.context(standard_units=["pm", "fs"]):
        result, moved, zero, best = study._place(
            xyz,
            center[None, None],
            axis[None],
            target,
            maps,
            center,
            4.0,
            np.array([np.pi / 2]),
            observed,
        )
        np.testing.assert_allclose(
            _read(result["offset"], "coordinates"), [3 * axis], atol=1e-12
        )
        np.testing.assert_allclose(_angle(result), [np.pi / 2], atol=1e-12)
        assert result["mapping_indices"] == [1]
        assert zero[0] > 2.0
        np.testing.assert_allclose(moved[0], expected, atol=1e-12)
        np.testing.assert_allclose(xyz[0], before + center)
        upper, status = study._check(
            result, moved, target, maps, zero, best, zero, np.array([3.0]), np.zeros(1)
        )
    np.testing.assert_allclose(upper, 0.0, atol=1e-12)
    assert status == ["reachable"]


def test_projections_use_the_rotated_mean_not_the_original_center():
    # The center is the origin of the turn. The heavy-atom mean is elsewhere.
    pos = np.array([[2.0, 0, 0], [-2.0, 0, 0], [0, 1.0, 0], [0, 0, 1.0]])
    reference = np.array([[0, 2.0, 0], [0, -2.0, 0], [-1.0, 0, 0], [0, 0, 1.0]]) + [
        0,
        0,
        3.0,
    ]
    xyz = np.array([pos, pos + [0, 0, 1.0]])
    centers = np.array([[[0.0, 0, 0]], [[0.0, 0, 1.0]]])
    axes = np.array([[0.0, 0.0, 1.0], [0.0, 0.0, -1.0]])
    maps = [list(range(4))]
    result, moved, zero, best = study._place(
        xyz,
        centers,
        axes,
        reference,
        maps,
        np.zeros(3),
        1.5,
        np.array([np.pi / 2, -np.pi / 2]),
        _rmsd(xyz, reference),
    )
    np.testing.assert_allclose(
        _read(result["offset"], "coordinates"), [[0, 0, 1.5]] * 2, atol=1e-9
    )
    np.testing.assert_allclose(
        moved, np.stack([reference - [0, 0, 1.5]] * 2), atol=1e-9
    )
    np.testing.assert_allclose(best, [1.5, 1.5])
    assert np.all(zero > best)
    assert np.all(_read(result["lower"]) <= 1.5)
    np.testing.assert_allclose(_angle(result) % (2 * np.pi), [np.pi / 2, 3 * np.pi / 2])


def test_half_step_across_zero_is_bounded_and_refined_only_when_needed():
    # A ring of radius 4. The optimum at -pi/8 is midway between grid points.
    angle = -np.pi / 8
    errors = np.array([[32.0], [-32 * np.cos(angle)], [-32 * np.sin(angle)]])
    offsets = np.zeros((3, 3))
    offsets[0, 0] = 3.49
    result = study._scan(errors, offsets, 1.5, 4.0, np.pi, steps=8, limit=8)
    assert result.lower < 1.99 < 2.0 < result.best
    assert study.parallel._classify(result.lower, result.best) == "unresolved"
    finer = study._scan(errors, offsets, 1.5, 4.0, np.pi, steps=8, limit=16)
    assert (finer.steps, finer.index, finer.mapping) == (16, 15, 0)
    np.testing.assert_allclose(finer.best, 1.99)
    extra = study._scan(errors, offsets, 1.5, 4.0, angle, steps=8, limit=16)
    assert (extra.steps, extra.index, extra.mapping) == (8, 8, 0)
    assert extra.grid > 2.0 and extra.best < 2.0
    offsets[0, 0] = 5.0
    assert study._scan(errors, offsets, 1.5, 4.0, angle, steps=8, limit=64).lower > 2.0


def test_all_mappings_compete_after_projection_against_an_explicit_circle():
    rng = np.random.default_rng(194)
    xyz = rng.normal(size=(3, 7, 3))
    center = xyz[:, :3].mean(1, keepdims=True)
    axes = np.eye(3)
    target = rng.normal(size=(5, 3)) + [0, 0, 1.5]
    maps = [list(range(5)), [0, 1, 3, 4, 2]]
    profiles, offsets = study._profiles(xyz, center, axes, target, maps, np.zeros(3))
    for i in range(3):
        angles = np.r_[np.arange(24) * np.pi / 12, 1.123]
        errors = []
        for t in angles:
            p = xyz[i, :5] - center[i]
            u = axes[i]
            x = (
                p * np.cos(t)
                + np.cross(u, p) * np.sin(t)
                + np.outer(p @ u, u) * (1 - np.cos(t))
            )
            shift = target.mean(0) - x.mean(0)
            x += shift * min(1.0, 1.5 / np.linalg.norm(shift))
            errors.append(_rmsd(x[maps], target))
        expected = np.array(errors)
        scan = study._scan(
            profiles[i], offsets[i], 1.5, 4.0, angles[-1], steps=24, limit=24
        )
        assert (scan.index, scan.mapping) == np.unravel_index(
            expected.argmin(), expected.shape
        )
        np.testing.assert_allclose(
            [scan.zero, scan.grid, scan.best],
            [expected[0].min(), expected[:-1].min(), expected.min()],
            atol=1e-12,
        )


def test_zero_turn_center_and_free_fit_controls_reject_inconsistent_bounds():
    xyz = np.zeros((1, 3, 3))
    target = np.zeros((3, 3))
    target[:, 2] = 3.5
    maps = [[0, 1, 2]]
    result = {"mapping_indices": [0], "lower": study.cdk._record([1.999], "rmsd")}
    moved = xyz + [0.0, 0.0, 1.5]
    two = np.array([2.0])

    def check(shift=2.0, rotation=3.0, free=0.0):
        return study._check(
            result,
            moved,
            target,
            maps,
            two,
            two,
            np.array([shift]),
            np.array([rotation]),
            np.array([free]),
        )

    assert check()[1] == ["reachable"]
    for bad in (
        dict(shift=2.01),
        dict(rotation=1.99),
        dict(free=2.01),
        dict(shift=np.nan),
    ):
        with pytest.raises(ValueError, match="combined placement bounds"):
            check(**bad)
    for radius, angle in ((0.0, 0.0), (1.5, np.nan), (1.5, 7.0)):
        with pytest.raises(ValueError, match="ring center"):
            study._place(
                xyz,
                xyz[:, :1],
                np.array([[0.0, 0.0, 1.0]]),
                target,
                maps,
                np.zeros(3),
                radius,
                np.array([angle]),
                np.array([3.5]),
            )


def test_reject_changed_turn_manifest_and_unpaired_inputs(tmp_path, monkeypatch):
    manifest = tmp_path / "SHA256SUMS"
    path = tmp_path / "editable/results.json"
    path.parent.mkdir()
    path.write_text('{"transfer_manifest":"other"}')
    sha = sha256(path.read_bytes()).hexdigest()
    manifest.write_text(sha + "  editable/results.json\n")
    with pytest.raises(ValueError, match="Digest mismatch"):
        study._diagnose(None, None, None, tmp_path)
    monkeypatch.setattr(study, "_TURNS", sha256(manifest.read_bytes()).hexdigest())
    with pytest.raises(ValueError, match="Unpaired turn archive"):
        study._diagnose(None, None, None, tmp_path)
