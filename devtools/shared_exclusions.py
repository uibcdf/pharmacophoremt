"""Two mapped aromatic faces in a synthetic receptor (#194)."""

import json
from math import dist

import numpy as np

import pharmacophoremt as phmt
from pharmacophoremt import pyunitwizard as puw


def _inventories(index, axis_sign, rotated, missing=False):
    # Coordinates in the aligned site, in nm. Atom 6 is the only moving atom.
    angles = np.arange(6) * np.pi / 3
    ring = 0.14 * np.column_stack((np.cos(angles), np.sin(angles), np.zeros(6)))
    xyz = np.vstack((ring, [0, 0, (1 - 2 * index) * 0.34]))
    rotation = np.roll(np.eye(3), 1, axis=0) if rotated else np.eye(3)
    shift = np.array([1.2, -0.4, 0.3]) if rotated else np.zeros(3)

    def record(kind, atoms, center, normal=None):
        return dict(
            kind=kind,
            atom_indices=atoms,
            direction=None,
            normal=normal,
            center=puw.quantity(rotation @ center + shift, "nm"),
        )

    context = dict(
        definition="classical_atomic_formal@1",
        selected_atom_indices=list(range(7)),
        structure_index=index,
        chemical_state="reference",
        recognition={"origin": "synthetic aromatic control"},
    )
    axis = puw.quantity(rotation @ np.array([0, 0, axis_sign]), "dimensionless")
    aromatic = dict(
        context,
        features=[record("aromatic ring", list(range(6)), ring.mean(axis=0), axis)],
    )
    volumes = dict(
        context,
        features=[
            record("included volume", [i], point)
            for i, point in enumerate(xyz)
            if i != 6 or not missing
        ],
    )
    return aromatic, volumes, rotation, shift, xyz


def _observe(index, axis_sign=1, rotated=False, missing=False):
    aromatic, volumes, rotation, shift, xyz = _inventories(
        index, axis_sign, rotated, missing
    )
    if {r["atom_indices"][0] for r in volumes["features"]} != set(range(7)):
        return {"status": "unassessed", "reason": "incomplete heavy atom mapping"}
    generated = phmt.modeler.from_receptor_features(
        aromatic,
        receptor_profile="donor_aromatic_faces",
        aromatic_distances=["0.30 nm"],
        radius="0.02 nm",
        donor_distances=["0.30 nm"],
        max_hypotheses=2,
        excluded_volume_inventory=volumes,
        excluded_volume_radius="0.12 nm",
    )
    enumeration = generated["report"]["enumeration"]
    if (
        not generated["complete"]
        or enumeration["total_possible"] != 2
        or enumeration["returned"] != 2
    ):
        raise ValueError("Incomplete aromatic enumeration")

    def original(site):
        return rotation.T @ (
            np.asarray(puw.get_value(site.center, to_unit="nm")) - shift
        )

    faces = {}
    for model in generated["models"]:
        target, *excluded = phmt.io.from_json(phmt.io.as_json(model)).interaction_sites
        point = original(target)
        label = "positive" if point[2] > 0 else "negative"
        np.testing.assert_allclose(
            point, [0, 0, 0.3 if label == "positive" else -0.3], atol=1e-10
        )
        by_atom = {site.metadata["atom_indices"][0]: site for site in excluded}
        if len(excluded) != 7 or set(by_atom) != set(range(7)):
            raise ValueError("Lost atom correspondence")
        margins = []
        for atom, center in enumerate(xyz):
            site = by_atom[atom]
            if (
                site.feature_name != "excluded volume"
                or site.metadata["structure_index"] != index
            ):
                raise ValueError("Unexpected exclusion origin")
            radius = float(puw.get_value(site.radius, to_unit="nm"))
            np.testing.assert_allclose(original(site), center, atol=1e-10)
            np.testing.assert_allclose(radius, 0.12)
            margins.append(round(dist(point, original(site)) - radius, 9))
        faces[label] = dict(
            target_z_nm=round(float(point[2]), 3),
            blocker_nm=margins[6],
            minimum_nm=min(margins),
            limiting_atoms=[i for i, x in enumerate(margins) if x == min(margins)],
            clear=min(margins) > 0,
        )
    if set(faces) != {"positive", "negative"}:
        raise ValueError("Missing face")
    return dict(
        structure_index=index,
        blocker_z_nm=float(xyz[6, 2]),
        faces=faces,
        any_clear=any(face["clear"] for face in faces.values()),
    )


def _measure():
    expected = [_observe(i) for i in range(2)]
    for sign, rotated in ((-1, False), (1, True), (-1, True)):
        if [_observe(i, sign, rotated) for i in range(2)] != expected:
            raise ValueError("Position-dependent result changed")
    return dict(structures=expected, missing=_observe(0, missing=True))


if __name__ == "__main__":
    print(json.dumps(_measure(), indent=2, sort_keys=True))
