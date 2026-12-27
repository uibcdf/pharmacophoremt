"""Rotate the seven multi-donor files and isolate donor identity in the contact order.

See devguide/pose_inspection_plan.md. A file retains all 96 original structure
indices. Each angle is a separate comparison with the same primary protein.
"""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np
from rdkit import Chem
from rdkit.Chem.rdMolAlign import CalcRMS
from scipy.spatial import cKDTree

import pharmacophoremt as phmt
from devtools import compare_secondary_acceptance as prior
from devtools import run_cdk2_pose_inspection as cdk
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.modeler import get_features

_POLAR = str(Path(prior._T4).parent)
_PAIR = "phmt-t4-receptors-20261211.WKLzxsqE"
_T4_DONORS = str(Path(prior._CONTACTS).parent)
_PINS = {
    _POLAR: "a6d7de1421f740b8036e77b4aa228d40d9592355fd7cd9e92552ab7fb5d8f8ac",
    _PAIR: "8542bf5f3a834d33fbaf47e8bdac15d40729d83e9cb6ceff8ee00904bb6554b7",
    _T4_DONORS: "5ed5e47531f4bfac596f82237a5e22e0b5af995dccc7d6d4dc791f1f8900a7d0",
    prior._CDK: "b63abbba54362f73920ac4996e245cadbe77ebe124c4766f218d50cfa69a1b4f",
}
_PRIMARY = {"T4": "1LGU", "CDK2": "1HCK"}
_SECONDARY = {"T4": "1LI2", "CDK2": "1HCL"}
_N = 96
_TURNS = 360


def _asset(root, archive, name):
    # Check only the named inputs. The same archive also holds reference errors.
    manifest = cdk._checked(root / archive / "SHA256SUMS", _PINS[archive])
    (digest,) = [
        line.split()[0]
        for line in manifest.read_text().splitlines()
        if Path(line.split(maxsplit=1)[1]) == Path(name)
    ]
    return cdk._checked(root / archive / name, digest)


def _receptors(root, panel):
    if panel == "T4":
        entries = json.loads(_asset(root, _PAIR, "geometry.json").read_bytes())
        systems = {}
        for name, item in entries.items():
            i = item["protein_atoms"].index([102, "GLN", "OE1", "O"])
            systems[name] = (prior._read_length(item["coordinates"], "coordinates"), i)
        return systems
    path = root / prior._CDK
    target = cdk._core(cdk._chain(path, "1HCK"))
    systems = {}
    for pdb, chain_id in [("1HCK", "A"), ("1HCL", "A")] + [
        (p, c) for p, c, _ in cdk._PANEL.values()
    ]:
        chain = cdk._chain(path, pdb, chain_id)
        atoms = cdk._atoms(chain)
        (i,) = [j for j, a in enumerate(atoms) if a[:4] == (81, "GLU", "O", "O")]
        coords = np.array([a[-1] for a in atoms])
        if pdb != "1HCK":
            coords, _ = cdk._transfer(chain, target, coords)
        systems[pdb] = (coords, i)
    return systems


def _axis(root, panel):
    disk = (
        _asset(root, _POLAR, "site/query.json")
        if panel == "T4"
        else _asset(root, prior._CDK, "freeze/disk.json")
    )
    query = json.loads(disk.read_bytes())
    shape = query["interaction_sites"][0]["shape"]
    if shape["type"] != "disk" or query["units"]["length"] != "nm":
        raise ValueError("Expected the archived query disk in nanometers")
    center = puw.quantity(np.array(shape["center"]), "nm")
    axis = np.array(shape["normal"])
    matrices = np.stack(
        [
            msm.structure.get_rotation_matrix_from_axis_angle(
                axis, puw.quantity(float(a), "degree")
            )
            for a in range(_TURNS + 1)
        ]
    )
    np.testing.assert_allclose(np.linalg.det(matrices), 1.0, atol=1e-12, rtol=0)
    return center, matrices


def _rotate(xyz, center, matrices):
    # One rotation per whole file. Structure indices stay ordered within each file.
    batch = np.repeat(xyz.reshape(1, -1, 3), len(matrices), axis=0)
    rotated = msm.structure.rotate(
        cdk._angstrom(batch), rotation=matrices, rotation_center=center
    )
    values = cdk._values(rotated).reshape((len(matrices),) + xyz.shape)
    np.testing.assert_allclose(values[[0, -1]] - xyz, 0.0, atol=1e-10, rtol=0)
    return values[:-1]


def _ligand(root, panel, key):
    path = (
        _asset(root, _POLAR, f"run/{key}-oriented.h5msm")
        if panel == "T4"
        else _asset(root, prior._CDK, f"freeze/{key}.h5msm")
    )
    return msm.h5msm.read(path)


def _masks(xyz, heavy, donors, protein, oxygen):
    # Negative means veto. Bit j represents the j-th unique prepared donor.
    if xyz.shape[:2] != (_TURNS, _N) or not np.isfinite(protein).all():
        raise ValueError("Incomplete comparison coordinates")
    points = xyz.reshape((-1, xyz.shape[-2], 3))
    nearest, _ = cKDTree(protein).query(
        points[:, heavy], distance_upper_bound=1.2, workers=1
    )
    veto = np.isfinite(nearest).any(axis=1)
    distances = cdk._distances(points[:, donors], protein[[oxygen]])[:, :, 0]
    mask = ((distances >= 2.5) & (distances <= 3.5)) @ (1 << np.arange(len(donors)))
    mask[veto] = -1
    return mask.reshape(xyz.shape[:2]).tolist(), distances.reshape(*xyz.shape[:2], -1)


def _indices(mask, donors):
    if mask == -1:
        return None
    return [atom for j, atom in enumerate(donors) if mask & (1 << j)]


def _orders(primary, secondary):
    same, disjoint, one, rest = [], [], [], []
    for i, (a, b) in enumerate(zip(primary, secondary, strict=True)):
        if a < 0:
            continue
        if a and b > 0:
            (same if a & b else disjoint).append(i)
        elif a or b > 0:
            one.append(i)
        else:
            rest.append(i)
    tail = one + rest
    return sorted(same + disjoint) + tail, same + disjoint + tail, disjoint


def _compare(primary, secondary, distances):
    each, common, events = [], [], []
    for angle, (left, right) in enumerate(zip(primary, secondary, strict=True)):
        a, b, different = _orders(left, right)
        each.append(a)
        common.append(b)
        for i in different:
            events.append(
                {
                    "angle_index": angle,
                    "structure_index": i,
                    "ranks": [a.index(i) + 1, b.index(i) + 1],
                    "distances": cdk._record(
                        [d[angle, i].tolist() for d in distances], "donor_oxygen"
                    ),
                }
            )
    return {"each": each, "same": common, "disjoint": events}


def _select(root):
    plan = {
        "manifests": _PINS,
        "angles": puw.QuantityRecord.from_quantity(
            puw.quantity(np.arange(_TURNS, dtype=float), "degree"),
            field="angle",
            unit="degree",
        ).to_dict(),
    }
    for panel, source in (("T4", prior._CONTACTS), ("CDK2", prior._PANEL)):
        data = prior._load(root / source, prior._SELECTION[source])
        entries = data["panels" if panel == "T4" else "panel"]
        proteins = _receptors(root, panel)
        axis = _axis(root, panel)
        plan[panel] = {}
        for key, row in entries.items():
            pairs = row["donor_hydrogen_pairs" if panel == "T4" else "pairs"]
            donors = sorted({d for d, _ in pairs})
            if len(donors) < 2:
                continue
            ligand = _ligand(root, panel, key)
            features = get_features(
                ligand, chemical_state="reference", features=["hb donor"]
            )
            if sorted(
                [list(f["atom_indices"]) for f in features["features"]]
            ) != sorted(pairs):
                raise ValueError("Changed donor identities")
            heavy = msm.select(ligand, selection='atom_type != "H"')
            xyz = _rotate(cdk._values(msm.get(ligand, coordinates=True)), *axis)
            masks, distances = {}, {}
            own = cdk._PANEL[key][0] if panel == "CDK2" else None
            for pdb, protein in proteins.items():
                if pdb == own:
                    continue
                masks[pdb], distances[pdb] = _masks(xyz, heavy, donors, *protein)
                if pdb in (_PRIMARY[panel], _SECONDARY[panel]):
                    expected = (
                        [r["donors"][pdb] for r in row["rows"]]
                        if panel == "T4"
                        else row["contacts"][pdb]
                    )
                    if [_indices(v, donors) for v in masks[pdb][0]] != expected:
                        raise ValueError(f"Changed zero-angle contacts for {key} {pdb}")
            primary = _PRIMARY[panel]
            comparisons = {
                p: _compare(
                    masks[primary], masks[p], (distances[primary], distances[p])
                )
                for p in masks
                if p != primary
            }
            plan[panel][key] = {
                "name": row.get("name", key),
                "donors": donors,
                "primary": primary,
                "masks": masks,
                "comparisons": comparisons,
            }
            print(
                panel,
                row.get("name", key),
                {k: len(v["disjoint"]) for k, v in comparisons.items()},
                flush=True,
            )
    return plan


def _errors(ligand, axis, saved, key):
    # The archived CDK2 reference was moved by the protein fit only.
    coords = cdk._values(msm.get(ligand, coordinates=True))
    indices = msm.select(ligand, selection='atom_type != "H"')
    rotated = _rotate(coords[:, indices], *axis)
    mol = Chem.RemoveHs(msm.convert(ligand, to_form="rdkit.Mol", structure_indices=0))
    if Chem.MolToInchiKey(mol) != key:
        raise ValueError("Unexpected ligand graph")
    aligned = prior._read_length(saved["aligned_coordinates"], "coordinates")
    reference = Chem.Mol(mol)
    reference.GetConformer().SetPositions(np.ascontiguousarray(aligned))
    conformer = mol.GetConformer()
    errors = np.empty((_TURNS, _N))
    for i, angle in enumerate(rotated):
        for j, pose in enumerate(angle):
            conformer.SetPositions(np.ascontiguousarray(pose))
            errors[i, j] = CalcRMS(mol, reference)
    if not np.isfinite(errors).all() or (errors < 0).any():
        raise ValueError("Incomplete crystal errors")
    np.testing.assert_allclose(
        errors[0], prior._read_length(saved["rmsds"], "rmsd"), atol=1e-8, rtol=0
    )
    return errors


def _recover(orders, errors):
    first, one, five = [], [], []
    for ids, row in zip(orders, errors, strict=True):
        hits = np.flatnonzero(row[ids] <= 2.0)
        first.append(int(hits[0]) + 1 if hits.size else None)
        one.append(int(np.count_nonzero(hits < 1)))
        five.append(int(np.count_nonzero(hits < 5)))
    return {"first_recovery_rank": first, "one": one, "five": five}


def _readback(root, selection, digest):
    plan = prior._load(selection, digest)
    if plan["manifests"] != _PINS or plan["CDK2"].keys() != cdk._PANEL.keys():
        raise ValueError("Unexpected selection inputs")
    original = prior._load(root / prior._PANEL, prior._SELECTION[prior._PANEL])
    saved = prior._load(root / prior._CDK_RESULTS, prior._RESULTS[prior._CDK_RESULTS])
    if saved["orders_sha256"] != prior._SELECTION[prior._PANEL]:
        raise ValueError("Unpaired CDK2 reference")
    axis = _axis(root, "CDK2")
    output = {
        "selection_sha256": digest,
        "reference_sha256": prior._RESULTS[prior._CDK_RESULTS],
        "cutoff": cdk._record(2.0, "rmsd"),
        "T4": {k: None for k in plan["T4"]},
        "CDK2": {},
    }
    for key, row in plan["CDK2"].items():
        ligand = _ligand(root, "CDK2", key)
        ref = saved["panel"][key]
        if (
            ref["reference"] in row["comparisons"]
            or ref["reference"] != cdk._PANEL[key][0]
        ):
            raise ValueError("Reference complex cannot screen its own ligand")
        errors = _errors(ligand, axis, ref, original["panel"][key]["inchikey"])
        output["CDK2"][key] = {
            "reference": ref["reference"],
            "rmsds": cdk._record(errors, "rmsd"),
            "comparisons": {
                p: {name: _recover(case[name], errors) for name in ("each", "same")}
                for p, case in row["comparisons"].items()
            },
        }
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["select", "readback"])
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--selection", type=Path)
    parser.add_argument("--digest")
    args = parser.parse_args()
    selecting = args.operation == "select"
    if selecting == bool(args.selection) or selecting == bool(args.digest):
        parser.error("Supply --selection and --digest only for readback")
    args.output.mkdir()
    with (
        ackredit.session("Donor identity"),
        ackredit.capture(
            "Panel rotation" if selecting else "Crystal errors"
        ) as capture,
        phmt.attribution(),
    ):
        if selecting:
            result = _select(args.root)
        else:
            result = _readback(args.root, args.selection, args.digest)
    name = "orders.json" if selecting else "results.json"
    raw = (
        json.dumps(result, sort_keys=True, allow_nan=False, separators=(",", ":"))
        + "\n"
    ).encode()
    (args.output / name).write_bytes(raw)
    (args.output / "attribution.json").write_text(capture.attribution.to_json() + "\n")
    print(sha256(raw).hexdigest(), name)


if __name__ == "__main__":
    main()
