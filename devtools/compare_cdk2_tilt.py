"""Test the fixed CDK2 tilt and center schedules at 96 placements per compound.

Selection reads only the transfer manifest, original poses, receptor geometry
and earlier decisions. Commit the plan digest before running readback. See
devguide/pose_inspection_plan.md for the predeclared paired comparison.
"""

import argparse
from hashlib import sha256
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np
import rdkit

import pharmacophoremt as phmt
from devtools import compare_cdk2_conformers as conformers
from devtools import compare_cdk2_fit_constraints as fixed
from devtools import compare_cdk2_placement as placement
from devtools import compare_cdk2_transfer as transfer
from devtools import compare_secondary_acceptance as prior
from devtools import run_cdk2_pose_inspection as cdk
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.screening import PoseEvaluator

_ARMS = ("original", "tilt", "wide", "wide_tilt")
_LIMITS = np.array([1.5, 4.0])  # angstrom


def _schedule():
    i = np.arange(cdk._COUNT)
    u = ((53 * i) % cdk._COUNT + 0.5) / cdk._COUNT
    tilt = np.arccos(1 - u * (1 - np.cos(np.pi / 6)))
    azimuth = (i * np.pi * (3 - np.sqrt(5))) % (2 * np.pi)
    return puw.quantity(tilt, "radian"), puw.quantity(azimuth, "radian")


def _rotations(normal):
    """Tilt about successive in-plane axes, starting at the half-turn tangent."""
    tilt, azimuth = _schedule()
    tangent = np.cross(normal, np.eye(3)[np.argmin(abs(normal))])
    axes = placement._rotations(normal, azimuth) @ tangent
    return np.stack(
        [
            msm.structure.get_rotation_matrix_from_axis_angle(axis, angle)
            for axis, angle in zip(axes, tilt, strict=True)
        ]
    )


def _variants(system, centers, query, rotations):
    """Rotate about each ring center and scale its displacement in 3D."""
    offsets = cdk._values(centers) - cdk._values(query)
    if np.any(np.linalg.norm(offsets, axis=-1) > _LIMITS[0]):
        raise ValueError("Unexpected original ring displacement")
    delta = cdk._angstrom(offsets * (_LIMITS[1] / _LIMITS[0] - 1))
    tilted = msm.structure.rotate(system, rotation=rotations, rotation_center=centers)
    return {
        "tilt": tilted,
        "wide": msm.structure.translate(system, translation=delta),
        "wide_tilt": msm.structure.translate(tilted, translation=delta),
    }


def _plan(pins):
    tilt, azimuth = _schedule()
    return {
        "transfer_manifest": conformers._MANIFEST,
        "sources_sha256": transfer._SOURCE_PIN,
        "intake_sha256": transfer._INTAKE_PIN,
        "limits": cdk._record(_LIMITS, "radius"),
        "angles": {
            name: puw.QuantityRecord.from_quantity(
                q, field="angle", unit="radian"
            ).to_dict()
            for name, q in (("tilt", tilt), ("axis_azimuth", azimuth))
        },
        "orders_sha256": pins,
    }


def _coordinates(system, row):
    """Bind the full precision coordinates in addition to the transfer digest."""
    transfer._check_pose(system, row)
    xyz = cdk._values(msm.get(system, coordinates=True))
    return sha256(np.ascontiguousarray(xyz, dtype="<f8").tobytes()).hexdigest()


def _choices(row):
    choices = transfer._choices(row)
    del choices["reserved"]
    return choices


def _select(root, output):
    pins = fixed._pins(root, conformers._MANIFEST)
    panel = transfer._panel()
    original = prior._load(
        root / "freeze/original/orders.json", pins["freeze/original/orders.json"]
    )
    if original.keys() != panel.keys():
        raise ValueError("Incomplete original panel")
    data = prior._load(
        root / "prepared/diagnostics.json", pins["prepared/diagnostics.json"]
    )
    receptors = {
        pdb: (
            prior._read_length(data[pdb]["coordinates"], "coordinates"),
            data[pdb]["oxygen"],
        )
        for pdb in ("1HCK", "1HCL")
    }
    query = phmt.io.load_json(
        cdk._checked(root / "prepared/disk.json", pins["prepared/disk.json"])
    )
    evaluator = PoseEvaluator(query)
    disk = query.interaction_sites[0].shape
    rotations = _rotations(
        np.asarray(puw.get_value(disk.normal, to_unit="dimensionless"))
    )
    records = {arm: {} for arm in _ARMS}
    for arm in records:
        (output / arm).mkdir()
    for code in panel:
        row = original[code]
        name = f"freeze/original/{code}.h5msm"
        if (
            pins[name] != pins[f"prepared/{code}.h5msm"]
            or transfer._choices(row) != row["inspection"]
        ):
            raise ValueError(f"Changed original placements or choices for {code}")
        source = cdk._checked(root / name, pins[name])
        system = msm.h5msm.read(source)
        transfer._check_pose(system, row)
        centers = placement._centers(system, data[code]["placement"])
        variants = _variants(system, centers, disk.center, rotations)
        for arm in _ARMS:
            path = output / arm / source.name
            if arm == "original":
                path.write_bytes(source.read_bytes())
                saved = msm.h5msm.read(cdk._checked(path, pins[name]))
                entry = row.copy()
            else:
                msm.convert(variants[arm], to_form=str(path))
                saved = msm.h5msm.read(path)
                screen, metrics = cdk._screen(
                    saved, evaluator, receptors, donorless=code == "LZM"
                )
                if screen["pairs"] != row["pairs"]:
                    raise ValueError(f"Changed donor identity for {code}")
                entry = {**row, **screen, "measurements": metrics}
            entry["exact_sha256"] = _coordinates(saved, entry)
            entry["inspection"] = _choices(entry)
            records[arm][code] = entry
            print(
                arm,
                code,
                len(entry["inspection"]["order"]),
                entry["inspection"]["contact_first"],
                flush=True,
            )

    digests = {}
    for arm, rows in records.items():
        path = output / arm / "orders.json"
        cdk._write(path, rows)
        digests[arm] = sha256(path.read_bytes()).hexdigest()
    path = output / "plan.json"
    cdk._write(path, _plan(digests))
    print(sha256(path.read_bytes()).hexdigest(), "plan.json")


def _preflight(selection, digest):
    plan = prior._load(selection / "plan.json", digest)
    pins = plan["orders_sha256"]
    if set(pins) != set(_ARMS) or plan != _plan(pins):
        raise ValueError("Changed tilt plan")
    panel = transfer._panel()
    records = {}
    for arm in _ARMS:
        folder = selection / arm
        rows = prior._load(folder / "orders.json", pins[arm])
        if rows.keys() != panel.keys():
            raise ValueError("Incomplete tilt panel")
        for code, row in rows.items():
            if _choices(row) != row["inspection"]:
                raise ValueError(f"Changed inspection order for {arm} {code}")
            system = msm.h5msm.read(folder / f"{code}.h5msm")
            if _coordinates(system, row) != row["exact_sha256"]:
                raise ValueError(f"Changed full precision coordinates for {arm} {code}")
        records[arm] = rows
    return records


def _evaluate(inspection, errors):
    return {
        "generated": cdk._prefix(list(range(cdk._COUNT)), errors),
        "eligible": cdk._prefix(sorted(inspection["order"]), errors),
        "contact_first": cdk._prefix(inspection["contact_first"], errors),
    }


def _readback(root, selection, digest, output):
    records = _preflight(selection, digest)
    target = cdk._core(cdk._chain(root, "1HCK", sources=transfer._SOURCES))
    graph = cdk._helper(root, "run_state_alternates.py", "ccd_graph")
    files = {}
    for arm, rows in records.items():
        files[arm] = {}
        for code, position in transfer._panel().items():
            aligned, fit, errors = cdk._reference(
                root,
                selection / arm,
                code,
                position,
                rows[code],
                target,
                graph,
                sources=transfer._SOURCES,
            )
            files[arm][code] = {
                "reference": position[0],
                "calpha_fit": fit,
                "aligned_coordinates": cdk._record(aligned, "coordinates"),
                "rmsds": cdk._record(errors, "rmsd"),
                **_evaluate(rows[code]["inspection"], errors),
            }
    path = output / "results.json"
    cdk._write(
        path,
        {
            "selection_sha256": digest,
            "cutoff": cdk._record(2.0, "rmsd"),
            "files": files,
        },
    )
    print(sha256(path.read_bytes()).hexdigest(), "results.json")


def _credit_alignment():
    """Record the executed protein fit and ligand comparison once per run."""
    with ackredit.scope("devtools.compare_cdk2_tilt.readback"):
        key = "pharmacophoremt:comparison:software:rdkit:" + rdkit.__version__
        ackredit.register_item(
            id=key,
            type="software",
            title="RDKit: Open-source cheminformatics",
            version=rdkit.__version__,
            url="https://www.rdkit.org",
        )
        ackredit.track_item(
            key,
            roles=["executed_software"],
            context={"operation": "CalcRMS"},
        )
        _credit_molsysmt("structure.least_rmsd_fit")


def _credit_molsysmt(operation):
    key = "pharmacophoremt:comparison:software:molsysmt:" + msm.__version__
    ackredit.register_item(
        id=key, type="software", title="MolSysMT", version=msm.__version__
    )
    ackredit.track_item(
        key, roles=["executed_software"], context={"operation": operation}
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["select", "readback"])
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--selection", type=Path)
    parser.add_argument("--digest")
    args = parser.parse_args()
    reading = args.operation == "readback"
    if reading != bool(args.selection) or reading != bool(args.digest):
        parser.error("Supply --selection and --digest only for readback")
    args.output.mkdir()
    with (
        ackredit.session("CDK2 parallel and tilted placements"),
        ackredit.capture(args.operation) as capture,
        phmt.attribution(),
    ):
        if reading:
            _readback(args.root, args.selection, args.digest, args.output)
            _credit_alignment()
        else:
            _select(args.root, args.output)
    (args.output / "attribution.json").write_text(capture.attribution.to_json() + "\n")


if __name__ == "__main__":
    main()
