"""Compare fixed-budget elastic and side-chain proposals for FKBP Tyr."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy.spatial import cKDTree

from devtools.fkbp12_ensemble import _coordinates, _sha
from devtools.fkbp_directions import _vectors
from devtools.fkbp_elastic_opening import _relax, _sample
from devtools.fkbp_elastic_targets import _paths
from devtools.fkbp_partition import _nearest, _vector
from devtools.fkbp_rotamer_targets import _archive
from devtools.fkbp_transfer import _load

_ARMS = ("elastic", "local", "combined")
_DISTANCES = (0.025, 0.05, 0.10)
_TARGETS = "7451472be5d61be3b04a80f1ee12860434f29068dc77656c3bc7962324d89fb0"
_COORDINATES = {
    "2ppp_A": "108558d7405262cbded860d6940f09473d3b8ec1246732a230c36cdc61fb56a3",
    "3kz7_A": "168520b292c5571c889c8e035f478796d36006c44ec2550eba59cd811a4afe54",
}
_QUARTETS = (
    ("N", "CA", "CB", "CG"),
    ("CA", "CB", "CG", "CD1"),
    ("CE1", "CZ", "OH", "HH"),
)


def _system(template, xyz):
    import molsysmt as msm

    from pharmacophoremt import pyunitwizard as puw

    result = msm.copy(template)
    msm.set(result, coordinates=puw.quantity(xyz[None], "nm"))
    return result


def _torsions(system, quartets):
    import molsysmt as msm

    from pharmacophoremt import pyunitwizard as puw

    angles = msm.structure.get_dihedral_angles(
        system, dihedral_quartets=quartets, pbc=False
    )
    return puw.get_value(angles, to_unit="radians")[0]


def _angular_distance(a, b):
    return (a - b + np.pi) % (2 * np.pi) - np.pi


def _rotate(system, quartets, angles, fixed):
    import molsysmt as msm

    from pharmacophoremt import pyunitwizard as puw

    turned = msm.structure.set_dihedral_angles(
        system,
        dihedral_quartets=quartets,
        angles=puw.quantity(angles, "radians"),
        pbc=False,
    )
    np.testing.assert_allclose(
        _angular_distance(_torsions(turned, quartets), angles), 0, rtol=0, atol=1e-8
    )
    np.testing.assert_allclose(
        _coordinates(turned)[0, fixed],
        _coordinates(system)[0, fixed],
        rtol=0,
        atol=1e-10,
    )
    return turned


def _tyr(system, mapping):
    import molsysmt as msm

    oxygen = int(mapping["pairs"][0, 0])
    residue, name, _ = mapping["keys"][oxygen]
    quartets = [
        [mapping["keys"].index((residue, name, atom)) for atom in q] for q in _QUARTETS
    ]
    [group] = msm.get(system, selection=[oxygen], group_index=True)
    # C-alpha and CB are axes of the first rotation. The aromatic ring and HH
    # are distal to the axes. Every other residue stays exactly in its pose.
    backbone = {"N", "C", "CA", "O", "OXT", "H", "HN", "HA", "CB"}
    fixed = [
        i
        for i, (res, _, atom) in enumerate(mapping["keys"])
        if res != residue or atom in backbone
    ]
    return int(group), quartets, fixed


def _alternatives(system, group, quartets):
    import molsysmt as msm

    ranked = msm.build.sample_side_chain_rotamers(
        system,
        [group],
        move_existing=True,
        max_attempts=32,
        max_candidates=2,
        overlap_threshold="0.04 nm",
    )
    receipts = ranked["report"]
    original = _torsions(system, quartets)
    result = []
    for variant, metadata in zip(
        ranked["molecular_systems"], receipts["candidates"], strict=True
    ):
        angles = _torsions(variant, quartets)
        for offset in (0, np.pi):
            request = np.array([angles[0], angles[1], original[2] + offset])
            result.append(
                dict(
                    angles=request.tolist(),
                    attempt=int(metadata["attempt"]),
                    hydroxyl_flip=bool(offset),
                    provider_overlap=metadata["contacts"]["n_overlaps"],
                )
            )
    return result, {
        k: receipts[k]
        for k in (
            "attempts",
            "search_size",
            "search_complete",
            "stop_reason",
            "status",
            "unavailable_groups",
            "rotamer_reference_sha256",
        )
    }


def _distances(coords, pairs):
    return np.linalg.norm(coords[pairs[:, 0]] - coords[pairs[:, 1]], axis=1)


class _Measure:
    """Fixed starting geometry for comparisons within a case."""

    def __init__(self, parent, ref, mapping, centers, target=None):
        self.parent = parent
        self.ref = ref
        self.mapping = mapping
        self.heavy = mapping["heavy"]
        self.edges = mapping["edges"]
        self.centers = centers
        self.target = target
        self.initial_lengths = _distances(parent, self.edges)
        self.initial_pairs = cKDTree(parent[self.heavy]).query_pairs(0.10)

    def __call__(self, coords):
        lengths = _distances(coords, self.mapping["pairs"])
        if np.any((lengths <= 0.07) | (lengths >= 0.14)):
            return dict(status="invalid_donor_geometry", xh_lengths_nm=lengths.tolist())
        trace = _vectors(coords[None], self.ref, self.mapping)
        tip = trace["targets"][0, 0]
        clearance = float(trace["margins"][0, 0])
        nearest = int(trace["nearest"][0, 0])
        label = int(_nearest(_vector(trace), self.centers)[0][0])
        changes = abs(_distances(coords, self.edges) - self.initial_lengths)
        idx = int(changes.argmax())
        contacts = cKDTree(coords[self.heavy]).query_pairs(0.10) - self.initial_pairs
        admissible = bool(changes[idx] <= 0.03 and not contacts)
        row = dict(
            status="measured",
            tip_nm=tip.tolist(),
            clearance_nm=clearance,
            nearest=nearest,
            label=label,
            xh_lengths_nm=lengths.tolist(),
            bond_witness=self.edges[idx].tolist(),
            max_bond_change_nm=float(changes[idx]),
            new_heavy_pairs=[
                [int(self.heavy[i]), int(self.heavy[j])] for i, j in sorted(contacts)
            ],
            structural=admissible,
            node_rms_nm=float(
                np.sqrt(
                    np.mean(
                        np.sum(
                            (
                                coords[self.mapping["ca"]]
                                - self.parent[self.mapping["ca"]]
                            )
                            ** 2,
                            axis=1,
                        )
                    )
                )
            ),
        )
        if self.target is not None:
            distance_to_target = float(np.linalg.norm(tip - self.target["tip_nm"][1]))
            row.update(
                destination_class=label >= 0 and label == self.target["classes"][1],
                target_error_nm=distance_to_target,
                hits=[
                    admissible and clearance > 0 and distance_to_target <= tol
                    for tol in _DISTANCES
                ],
            )
        return row


def _summarize(rows):
    assessed = [x for x in rows if x["status"] == "measured"]
    return dict(
        slots=len(rows),
        available=sum(x["status"] != "unavailable" for x in rows),
        measured=len(assessed),
        clear=sum(x["clearance_nm"] > 0 for x in assessed),
        structural=sum(x["structural"] for x in assessed),
        hit=[sum(row["hits"][j] for row in assessed) for j in range(3)],
    )


def _run_case(template, observed, ref, mapping, centers, target, output):
    import elastnetmt as enm

    output.mkdir()
    parent = observed[0]
    measure = _Measure(parent, ref, mapping, centers, target)
    system = _system(template, parent)
    group, quartets, fixed = _tyr(system, mapping)
    angles_from = _torsions(system, quartets)
    angles_to = _torsions(_system(template, observed[1]), quartets)
    oracle = _rotate(system, quartets, angles_to, fixed)
    choices, library = _alternatives(system, group, quartets)
    network = enm.AnisotropicNetworkModel(
        system,
        selection='atom_name=="CA"',
        structure_index=0,
        cutoff="12 angstrom",
        pbc=False,
    )
    coefficients = np.random.default_rng(220).normal(size=(4, 3))
    coefficients /= np.linalg.norm(coefficients, axis=1, keepdims=True)
    samples, ledger = _sample(network, coefficients, 0.04, output / "elastic.zip")
    np.testing.assert_array_equal(samples.atom_indices, np.arange(len(mapping["keys"])))
    xyz = _coordinates(samples.molecular_system)
    np.testing.assert_allclose(xyz[0], parent, atol=1e-9, rtol=0)
    models = dict(
        parent=system, destination=_system(template, observed[1]), oracle=oracle
    )
    for idx, draw in sorted(ledger.items()):
        elastic = None
        if draw["status"] == "retained":
            elastic_xyz = xyz[draw["structure_index"]]
            node_displacement = elastic_xyz[mapping["ca"]] - parent[mapping["ca"]]
            np.testing.assert_allclose(
                np.sqrt(np.mean(np.sum(node_displacement**2, axis=1))),
                0.04,
                atol=1e-8,
                rtol=0,
            )
            elastic = _system(template, elastic_xyz)
            models[f"elastic{idx}"] = elastic
        if idx < len(choices):
            angles = np.asarray(choices[idx]["angles"])
            models[f"local{idx}"] = _rotate(system, quartets, angles, fixed)
            if elastic is not None:
                models[f"combined{idx}"] = _rotate(elastic, quartets, angles, fixed)
    coords = {key: _coordinates(model)[0] for key, model in models.items()}
    rows = {key: measure(x) for key, x in coords.items()}
    if (
        rows["parent"]["nearest"] != target["nearest"][0]
        or rows["destination"]["nearest"] != target["nearest"][1]
    ):
        raise ValueError("Changed blocker on the saved atom axis")
    np.testing.assert_allclose(
        [rows["parent"]["tip_nm"], rows["destination"]["tip_nm"]],
        target["tip_nm"],
        atol=1e-8,
        rtol=0,
    )
    proposals = {
        arm: [rows.get(f"{arm}{i}", dict(status="unavailable")) for i in range(4)]
        for arm in _ARMS
    }
    relaxed = {}
    for key in ("parent", *[arm + "0" for arm in _ARMS]):
        if key not in models:
            relaxed[key] = dict(status="unavailable")
            continue
        try:
            relaxed_system, report = _relax(models[key])
        except (ValueError, RuntimeError) as error:
            relaxed[key] = dict(status="failed", reason=str(error))
            continue
        moved = _coordinates(relaxed_system)[0]
        coords["relaxed_" + key] = moved
        relaxed[key] = dict(**measure(moved), minimization=report)
    np.savez_compressed(output / "coordinates.npz", **coords)
    return dict(
        target=target,
        torsions_from_degrees=np.rad2deg(angles_from).tolist(),
        torsions_to_degrees=np.rad2deg(angles_to).tolist(),
        torsion_delta_degrees=np.rad2deg(
            _angular_distance(angles_to, angles_from)
        ).tolist(),
        library=library,
        torsion_requests=choices,
        group=group,
        quartets=quartets,
        draws=ledger,
        parent=rows["parent"],
        oracle=rows["oracle"],
        destination=rows["destination"],
        proposals=proposals,
        summary={arm: _summarize(p) for arm, p in proposals.items()},
        relaxed=relaxed,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("transfer", "original", "frozen_input", "selection", "output"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    if (
        _sha(args.selection) != _TARGETS
        or _sha(args.frozen_input / "targets.json") != _TARGETS
    ):
        raise ValueError("The selected target file differs from the registered source")
    args.output.mkdir()
    selection = json.loads(args.selection.read_text())
    result = {}
    for entry, frozen in selection.items():
        base, kin = _paths(args.transfer, "nm", entry)
        centers = _load(kin / "models.npz")["directional"]
        source = args.frozen_input / f"{entry}.npz"
        if _sha(source) != _COORDINATES[entry]:
            raise ValueError(
                "The selected coordinates differ from the frozen observations"
            )
        coords = _load(source)
        with TemporaryDirectory() as scratch:
            template, mapping, _ = _archive(
                args.transfer, args.original, Path(scratch), entry
            )
        np.testing.assert_allclose(
            _vectors(coords["reference"][None], coords["reference"], mapping)[
                "targets"
            ],
            _load(base / "reference.npz")["targets"],
            atol=1e-10,
            rtol=0,
        )
        result[entry] = {}
        for mechanism, state in frozen["cases"].items():
            if state["chosen"] is None:
                result[entry][mechanism] = None
                continue
            print(entry, mechanism, flush=True)
            result[entry][mechanism] = _run_case(
                template,
                coords[mechanism],
                coords["reference"],
                mapping,
                centers,
                state["chosen"],
                args.output / f"{entry}-{mechanism}",
            )
    with (args.output / "report.json").open("x") as stream:
        print(json.dumps(result, indent=2, allow_nan=False), file=stream)


if __name__ == "__main__":
    main()
