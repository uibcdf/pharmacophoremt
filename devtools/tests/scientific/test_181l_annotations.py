"""Offline controls for 181L pose identities, unavailable evidence and geometry."""

from copy import deepcopy

import numpy as np
import pytest

from devtools import annotate_181l_poses as study
from devtools import check_181l_pose_geometry as control
from pharmacophoremt import pyunitwizard as puw


def _site(center):
    return {
        "features": ["excluded volume"],
        "shape": {"type": "sphere", "center": center, "radius": 0.12},
    }


def _case():
    # Carbon order is C1..C6, followed by the two substituents.
    phi = np.arange(6) * np.pi / 3
    ring = np.column_stack((np.cos(phi), np.sin(phi), np.zeros(6)))
    points = np.vstack([ring, [2.0, 0, 0], [-2.0, 0, 0]])
    disk = {
        "features": ["aromatic ring"],
        "essential": True,
        "shape": {
            "type": "disk",
            "normal": [0, 0, -1],
            "center": [0, 0, 0],
            "radius": 0.4,
        },
    }
    sites = [disk] + [_site([i + 1, 0, 0]) for i in range(35)]
    return (
        {"units": {"length": "nm"}, "interaction_sites": sites},
        {"value": points.tolist(), "unit": "angstrom"},
        list(range(80, 88)),
    )


def test_angle_sign_substituent_veto_and_index_spaces():
    query, pose, atoms = _case()
    with puw.context(standard_units=["pm", "fs"]):
        _, cosine, _, assigned, clashes = control._geometry(query, pose, atoms)
        assert assigned and not clashes and cosine == pytest.approx(1)
        query["interaction_sites"][3] = _site([0.31, 0, 0])
        *_, assigned, clashes = control._geometry(query, pose, atoms)
        assert assigned and clashes == [dict(site_index=3, atom_index=86)]


def test_plane_and_center_each_can_prevent_an_assignment():
    query, pose, atoms = _case()
    shape = query["interaction_sites"][0]["shape"]
    shape["normal"] = [1, 0, 0]
    assert not control._geometry(query, pose, atoms)[3]
    shape["normal"] = [0, 0, 1]
    shape["center"] = [0.401, 0, 0]
    assert not control._geometry(query, pose, atoms)[3]
    shape["center"] = [0.4, 0, 0]
    with pytest.raises(ValueError, match="Ambiguous disk"):
        control._geometry(query, pose, atoms)


def test_refuse_unverified_units_degenerate_ring_and_reused_atom():
    query, pose, atoms = _case()
    with pytest.raises(ValueError, match="distinct"):
        control._geometry(query, pose, atoms[:-1] + atoms[:1])
    with pytest.raises(ValueError, match="Indeterminate"):
        control._geometry(query, dict(pose, value=np.zeros((8, 3)).tolist()), atoms)
    with pytest.raises(ValueError, match="nm query"):
        control._geometry(dict(query, units={"length": "angstrom"}), pose, atoms)


def test_source_to_carrier_site_map_checks_indices_and_positions():
    query, _, _ = _case()
    xyz = np.array(
        [s["shape"]["center"] for s in query["interaction_sites"][1:]], float
    )
    pairs = [[i + 10, 34 - i] for i in range(35)]
    retained = list(range(44, 9, -1))
    study._check_site(pairs, retained, xyz[::-1], query)
    with pytest.raises(ValueError, match="atom map"):
        study._check_site(pairs, retained[::-1], xyz[::-1], query)
    with pytest.raises(AssertionError):
        study._check_site(pairs, retained, xyz, query)


def test_identity_is_job_and_pose_and_absent_bindings_are_unscored():
    outside = dict(
        job={"id": "one"},
        original_pose={"pose_id": "pose_1"},
        entry=None,
        annotation=None,
        reason="outside_named_entries",
    )
    unmapped = dict(
        outside, job={"id": "two"}, entry="named", reason="no_saved_geometry_binding"
    )
    negative = dict(
        unmapped,
        job={"id": "three"},
        reason=None,
        annotation={"decision": {"status": "not_matched"}},
    )
    rows = [outside, unmapped, negative]
    assert study._summary(rows) == dict(
        outside_named_entries=1, no_saved_geometry_binding=1, not_matched=1
    )
    with pytest.raises(ValueError, match="Duplicate"):
        study._summary([*rows, deepcopy(unmapped)])
    with pytest.raises(ValueError, match="reason"):
        study._summary([dict(unmapped, reason=None)])
    with pytest.raises(ValueError, match="Unexpected annotation"):
        study._summary([dict(negative, entry=None)])


def test_independent_check_rejects_a_changed_native_report():
    from pharmacophoremt import Pharmacophore
    from pharmacophoremt.interaction_site import InteractionSite
    from pharmacophoremt.interaction_site.shape import Disk, Sphere
    from pharmacophoremt.screening import PoseEvaluator
    from phmt_test_support.absence_inputs import system

    query, points, _ = _case()
    coordinates = dict(points, value=points["value"][:6])
    source = system("c1ccccc1", coordinates["value"], unit="angstrom")
    model = Pharmacophore()
    model.add_interaction_site(
        InteractionSite(
            Disk(center="[0,0,0] nm", normal=[0, 0, -1], radius="0.4 nm"),
            "aromatic ring",
            essential=True,
        )
    )
    for site in query["interaction_sites"][1:]:
        center = puw.quantity(site["shape"]["center"], "nm")
        model.add_interaction_site(
            InteractionSite(Sphere(center, "0.12 nm"), "excluded volume")
        )
    native = PoseEvaluator(model).evaluate(source)
    pose = dict(coordinates=coordinates)
    binding = dict(atom_indices=list(range(6)))
    checked = control._verify(query, pose, binding, native)
    assert (
        checked["status"] == "matched"
        and checked["assigned_atom_indices"] == binding["atom_indices"]
    )
    row = dict(native_result=native)
    assert not any(control._compare_reports(deepcopy(row), deepcopy(row)).values())
    shifted = deepcopy(row)
    shifted["native_result"]["assignments"][0]["distance"] = control._measure(
        0.2, "distance", "nm"
    )
    with pytest.raises(ValueError, match="distance disagrees"):
        control._compare_reports(deepcopy(row), shifted)
    wrong = deepcopy(native)
    wrong["assignments"][0]["atom_indices"] = [0, 1, 2, 3, 4, 4]
    with pytest.raises(ValueError, match="assignment"):
        control._verify(query, pose, binding, wrong)
    with pytest.raises(ValueError, match="vetoes"):
        control._verify(
            query,
            pose,
            binding,
            dict(native, excluded_volume_clashes=[dict(site_index=5, atom_index=4)]),
        )
