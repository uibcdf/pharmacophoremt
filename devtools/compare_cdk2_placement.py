"""Separate ligand orientation and ring center displacement at 96 CDK2 poses.

See devguide/pose_inspection_plan.md for the predeclared schedule. Selection
does not open any reference complex. Readback takes the digest of plan.json.
"""

import argparse
import json
import shutil
from hashlib import sha256
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np
import rdkit

import pharmacophoremt as phmt
from devtools import compare_donor_identity as identity
from devtools import compare_secondary_acceptance as previous
from devtools import run_cdk2_pose_inspection as cdk
from devtools.l99a_site_placement import pose_coordinate_digest
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.screening import PoseEvaluator

_ARMS = ("original", "turn", "shift", "combined")
_N = 96


def _schedule():
    return puw.quantity(((37 * np.arange(_N)) % _N + 0.5) * 3.75, "degree")


def _rotations(normal, angles):
    return np.stack(
        [
            msm.structure.get_rotation_matrix_from_axis_angle(normal, angle)
            for angle in angles
        ]
    )


def _centers(system, placement):
    rings = placement["ring_atom_indices"]
    selected = placement["ring_index_by_pose"]
    if not rings or selected != [(i // 4) % len(rings) for i in range(_N)]:
        raise ValueError("Unexpected CDK2 ring schedule")
    centers = msm.structure.get_center(system, selection=rings, num_threads=1)
    return cdk._angstrom(cdk._values(centers)[np.arange(_N), selected, None, :])


def _variants(system, centers, query, rotations):
    turn = msm.structure.rotate(system, rotation=rotations, rotation_center=centers)
    moved = msm.structure.rotate(centers, rotation=rotations, rotation_center=query)
    delta = cdk._angstrom(cdk._values(moved) - cdk._values(centers))
    shift = msm.structure.translate(system, translation=delta)
    combined = msm.structure.translate(turn, translation=delta)
    direct = msm.structure.rotate(
        msm.get(system, element="atom", coordinates=True),
        rotation=rotations,
        rotation_center=query,
    )
    np.testing.assert_allclose(
        cdk._values(msm.get(combined, element="atom", coordinates=True)),
        cdk._values(direct),
        atol=1e-8,
        rtol=0,
    )
    return {"turn": turn, "shift": shift, "combined": combined}


def _all_orders(contacts):
    left, right = (contacts[name] for name in ("1HCK", "1HCL"))
    if len(left) != _N or len(right) != _N:
        raise ValueError("Expected two complete CDK2 screens")
    orders = cdk._orders(
        [previous._donors(x) for x in left], [previous._donors(x) for x in right]
    )

    # Encode the prepared atom indices directly, preserving veto versus no contact.
    def masks(rows):
        return [-1 if s is None else sum(1 << d for d in set(s)) for s in rows]

    each, same, _ = identity._orders(masks(left), masks(right))
    return {**orders, "each": each, "same": same}


def _choices(orders):
    return {
        method: {str(n): ids[:n] for n in cdk._BUDGETS}
        for method, ids in orders.items()
    }


def _plan(digests):
    angles = puw.QuantityRecord.from_quantity(_schedule(), field="angle", unit="degree")
    return {
        "source_manifest": identity._PINS[previous._CDK],
        "angles": angles.to_dict(),
        "orders_sha256": digests,
    }


def _select(root, output):
    def asset(name):
        return identity._asset(root, previous._CDK, "freeze/" + name)

    original = json.loads(asset("orders.json").read_bytes())
    diagnostics = json.loads(asset("diagnostics.json").read_bytes())
    receptors = {
        pdb: (
            previous._read_length(diagnostics[pdb]["coordinates"], "coordinates"),
            diagnostics[pdb]["oxygen"],
        )
        for pdb in ("1HCK", "1HCL")
    }
    disk = asset("disk.json")
    query = phmt.io.load_json(disk)
    evaluator = PoseEvaluator(query)
    site = query.interaction_sites[0].shape
    normal = np.asarray(puw.get_value(site.normal, to_unit="dimensionless"))
    rotations = _rotations(normal, _schedule())
    panels = {name: {} for name in _ARMS}
    for name in _ARMS:
        (output / name).mkdir()
    for code in cdk._PANEL:
        source = asset(f"{code}.h5msm")
        system = msm.h5msm.read(source)
        expected = original["panel"][code]
        centers = _centers(system, diagnostics[code]["placement"])
        variants = _variants(system, centers, site.center, rotations)
        for name in _ARMS:
            path = output / name / source.name
            if name == "original":
                shutil.copyfile(source, path)
            else:
                msm.convert(variants[name], to_form=str(path))
            saved = msm.h5msm.read(path)
            if list(msm.get(saved, structure_id=True)) != list(map(str, range(_N))):
                raise ValueError("Changed structure order")
            row, metrics = cdk._screen(saved, evaluator, receptors)
            if row["pairs"] != expected["pairs"] or row["disk"] != ["matched"] * _N:
                raise ValueError(f"Changed donor inventory or disk match for {code}")
            if name == "original" and any(row[k] != expected[k] for k in row):
                raise ValueError(f"Changed original screen for {code}")
            orders = _all_orders(row["contacts"])
            panels[name][code] = {
                **{k: expected[k] for k in ("inchikey", "ccd_atoms", "smiles")},
                **row,
                "measurements": metrics,
                "orders": orders,
                "choices": _choices(orders),
            }
            print(code, name, len(orders["shared"]), orders["shared"][:5], flush=True)

    digests = {}
    for name, panel in panels.items():
        path = output / name / "orders.json"
        cdk._write(path, {"sources_sha256": original["sources_sha256"], "panel": panel})
        digests[name] = sha256(path.read_bytes()).hexdigest()
    path = output / "plan.json"
    cdk._write(path, _plan(digests))
    print(sha256(path.read_bytes()).hexdigest(), "plan.json")


def _preflight(selection, digest):
    plan = previous._load(selection / "plan.json", digest)
    digests = plan["orders_sha256"]
    if set(digests) != set(_ARMS) or plan != _plan(digests):
        raise ValueError("Unexpected source, angles or placement files")
    for name, pin in digests.items():
        folder = selection / name
        panel = previous._load(folder / "orders.json", pin)["panel"]
        if panel.keys() != cdk._PANEL.keys():
            raise ValueError("Incomplete CDK2 panel")
        for code, row in panel.items():
            orders = _all_orders(row["contacts"])
            if row["orders"] != orders or row["choices"] != _choices(orders):
                raise ValueError("Changed inspection order or prefix")
            system = msm.h5msm.read(folder / f"{code}.h5msm")
            xyz = cdk._values(msm.get(system, coordinates=True))
            if (
                xyz.shape[0] != _N
                or pose_coordinate_digest(xyz) != row["coordinates_sha256"]
            ):
                raise ValueError(f"Changed coordinates for {code} in {name}")
    return digests


def _readback(root, selection, digest, output):
    digests = _preflight(selection, digest)
    for name in _ARMS:
        print(name, flush=True)
        (output / name).mkdir()
        cdk._readback(
            root / previous._CDK, selection / name, digests[name], output / name
        )
    # The direct CalcRMS calls in the CDK2 readback run outside PHMT's feature capture.
    key = "pharmacophoremt:comparison:software:rdkit:" + rdkit.__version__
    ackredit.register_item(
        id=key,
        type="software",
        title="RDKit: Open-source cheminformatics",
        version=rdkit.__version__,
        url="https://www.rdkit.org",
    )
    with ackredit.scope("devtools.compare_cdk2_placement.readback"):
        ackredit.track_item(
            key, roles=["executed_software"], context={"operation": "CalcRMS"}
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["select", "readback"])
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--selection", type=Path)
    parser.add_argument("--digest")
    args = parser.parse_args()
    readback = args.operation == "readback"
    if readback != bool(args.selection) or readback != bool(args.digest):
        parser.error("Supply --selection and --digest only for readback")
    args.output.mkdir()
    with (
        ackredit.session("CDK2 placement"),
        ackredit.capture(args.operation) as capture,
        phmt.attribution(),
    ):
        if readback:
            _readback(args.root, args.selection, args.digest, args.output)
        else:
            _select(args.root, args.output)
    (args.output / "attribution.json").write_text(capture.attribution.to_json() + "\n")


if __name__ == "__main__":
    main()
