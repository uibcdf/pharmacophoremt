"""Offline tests for the paired CDK2 tilt and displacement experiment."""

from hashlib import sha256

import numpy as np
import pytest

from devtools import compare_cdk2_tilt as study
from devtools.tests.scientific.test_cdk2_transfer import _screen
from pharmacophoremt import pyunitwizard as puw


def test_midpoints_cover_the_cone_and_use_the_fixed_tangent_and_axis_order():
    normal = np.array([1.0, -2.0, 3.0]) / np.sqrt(14)
    with puw.context(standard_units=["pm", "fs"]):
        plan = study._plan({})
        rotations = study._rotations(normal)

        def radians(name):
            q = puw.QuantityRecord.from_dict(plan["angles"][name]).to_quantity(
                field="angle", unit="radian"
            )
            return puw.get_value(q, to_unit="radian")

        np.testing.assert_allclose(
            study.prior._read_length(plan["limits"], "radius"), [1.5, 4.0]
        )
        tilt = radians("tilt")
        azimuth = radians("axis_azimuth")
    rotated = rotations @ normal
    np.testing.assert_allclose(np.linalg.det(rotations), 1.0, atol=1e-12, rtol=0)
    np.testing.assert_allclose(rotated @ normal, np.cos(tilt), atol=1e-12, rtol=0)
    u = (1 - rotated @ normal) / (1 - np.sqrt(3) / 2)
    np.testing.assert_allclose(
        96 * u, ((53 * np.arange(96)) % 96) + 0.5, atol=1e-10, rtol=0
    )
    np.testing.assert_allclose(np.sort(96 * u), np.arange(96) + 0.5)
    axes = np.cross(normal, rotated) / np.sin(tilt[:, None])
    start = np.cross(normal, [1.0, 0.0, 0.0])
    np.testing.assert_allclose(axes[0], start / np.linalg.norm(start), atol=1e-12)
    np.testing.assert_allclose(np.diff(azimuth) % (2 * np.pi), np.pi * (3 - np.sqrt(5)))
    np.testing.assert_allclose(axes @ axes[0], np.cos(azimuth), atol=1e-12)
    np.testing.assert_allclose(
        axes @ np.cross(normal, axes[0]), np.sin(azimuth), atol=1e-12
    )


def test_tilt_and_expansion_preserve_internal_geometry_and_index():
    center = np.array([10.0, 20.0, 30.0])
    offsets = np.array([[[0.0, 0.0, 1.5]], [[0.6, -0.6, 0.0]]])
    xyz = (
        center
        + offsets
        + np.array([[1.0, 0.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])
    )
    with puw.context(standard_units=["pm", "fs"]):
        source = puw.quantity(xyz.copy(), "angstrom")
        query = puw.quantity(center / 10, "nm")
        centers = puw.quantity((center + offsets) * 100, "pm")
        rotations = study.placement._rotations(
            np.array([0.0, 1.0, 0.0]), puw.quantity([90.0, -90.0], "degree")
        )
        variants = study._variants(source, centers, query, rotations)
        np.testing.assert_allclose(study.cdk._values(source), xyz)
        for arm, poses in variants.items():
            moved = study.cdk._values(poses)
            actual = moved[:, :2].mean(axis=1, keepdims=True)
            expected = center + offsets * (4 / 1.5 if arm.startswith("wide") else 1)
            np.testing.assert_allclose(actual, expected, atol=1e-12)
            relative = moved - actual
            if "tilt" in arm:
                np.testing.assert_allclose(
                    relative[0], [[0, 0, -1], [0, 0, 1], [1, 0, 0]], atol=1e-12
                )
                np.testing.assert_allclose(relative[1], -relative[0], atol=1e-12)
            else:
                np.testing.assert_allclose(
                    moved - expected, xyz - center - offsets, atol=1e-12
                )
        with pytest.raises(ValueError, match="displacement"):
            study._variants(
                source,
                centers,
                puw.quantity(center - [0, 0, 0.01], "angstrom"),
                rotations,
            )


def test_only_contact_first_choices_and_complete_accounting_for_short_pools():
    for n in range(9):
        row = _screen(n)
        order = study._choices(row)
        assert "reserved" not in order
        assert order["contact_first"] == order["order"][:5]
        assert order["shortfall"] == max(0, 5 - n)
        errors = [2.0] * 96
        errors[0] = 2.000001
        counts = study._evaluate(order, errors)
        assert counts["generated"]["count"] == 95
        assert counts["eligible"]["count"] == max(0, n - 1)
        assert (counts["contact_first"]["best"] is None) == (n == 0)
    assert order["contact_first"] == [2, 3, 0, 4, 1]
    assert counts["contact_first"]["recovered"] == [2, 3, 4, 1]


def test_digest_and_schedule_checked_before_loading_any_reference(tmp_path):
    path = tmp_path / "plan.json"
    pins = dict.fromkeys(study._ARMS, "a" * 64)
    plan = study._plan(pins)
    plan["angles"]["tilt"]["values"][5] += 0.1
    study.cdk._write(path, plan)
    for digest in ("0" * 64, sha256(path.read_bytes()).hexdigest()):
        with pytest.raises(ValueError, match="Digest mismatch|tilt plan"):
            study._readback(tmp_path / "absent", tmp_path, digest, tmp_path)
    study.cdk._write(path, study._plan({"original": "a" * 64}))
    with pytest.raises(ValueError, match="tilt plan"):
        study._preflight(tmp_path, sha256(path.read_bytes()).hexdigest())


def test_preflight_rechecks_the_positions_and_choices_before_crystal_access(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(study.transfer, "_panel", lambda: {"X": ("1ABC", "A", 0)})
    monkeypatch.setattr(study.msm.h5msm, "read", lambda path: object())
    monkeypatch.setattr(study, "_coordinates", lambda *args: "same")
    row = _screen()
    row["inspection"] = study._choices(row)
    row["exact_sha256"] = "changed"
    folder = tmp_path / "original"
    folder.mkdir()
    path = folder / "orders.json"
    plan = tmp_path / "plan.json"
    for field in ("full precision", "inspection order"):
        study.cdk._write(path, {"X": row})
        pins = dict.fromkeys(study._ARMS, sha256(path.read_bytes()).hexdigest())
        study.cdk._write(plan, study._plan(pins))
        with pytest.raises(ValueError, match=field):
            study._readback(
                tmp_path / "absent",
                tmp_path,
                sha256(plan.read_bytes()).hexdigest(),
                tmp_path,
            )
        row["exact_sha256"] = "same"
        row["inspection"]["contact_first"].reverse()


def test_full_precision_digest_distinguishes_sub_rounding_changes(monkeypatch):
    xyz = np.zeros((96, 2, 3))
    row = {"coordinates_sha256": study.cdk.pose_coordinate_digest(xyz)}

    def get(system, *, coordinates=False, structure_id=False):
        return study.cdk._angstrom(xyz) if coordinates else list(map(str, range(96)))

    monkeypatch.setattr(study.msm, "get", get)
    first = study._coordinates(None, row)
    xyz[93, 1, 2] = 1e-12
    assert study._coordinates(None, row) != first
    xyz[0, 1, 2] = 1.0
    with pytest.raises(ValueError, match="pose coordinates"):
        study._coordinates(None, row)
