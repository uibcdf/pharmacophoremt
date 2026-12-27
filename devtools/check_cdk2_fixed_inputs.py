"""Replay the archived CDK2 transfer screen without opening ligand references.

Use the original freeze and its manifest. No pose is generated or selected
by a new rule. The returned input ledger binds all four orders per compound.
"""

import argparse
from hashlib import sha256
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np
import rdkit
from rdkit import Chem

import pharmacophoremt as phmt
from devtools import compare_cdk2_conformers as conformers
from devtools import compare_cdk2_fit_constraints as fixed
from devtools import compare_cdk2_placement as placement
from devtools import compare_cdk2_tilt as tilt
from devtools import compare_cdk2_transfer as transfer
from devtools import compare_secondary_acceptance as prior
from devtools import run_cdk2_pose_inspection as cdk
from pharmacophoremt.screening import PoseEvaluator

_MANIFEST = conformers._MANIFEST
_PLAN = "7665b2c5d0158108a93abdf270be8af3cc8ac3266e5428d11da3fa99279b5676"


def _open_inputs(root):
    pins = fixed._pins(root, _MANIFEST)
    freeze = root / "freeze"
    plan = prior._load(freeze / "plan.json", _PLAN)
    for name, digest in plan["preparation"].items():
        cdk._checked(root / "prepared" / name, digest)
    for arm in placement._ARMS:
        for code in transfer._panel():
            name = f"freeze/{arm}/{code}.h5msm"
            cdk._checked(root / name, pins[name])
    records = transfer._preflight(freeze, _PLAN)
    diagnostics = prior._load(
        root / "prepared/diagnostics.json", pins["prepared/diagnostics.json"]
    )
    return pins, records, diagnostics


def _graph(system):
    """Preserve the order of atoms and bonds, including indexed hydrogen atoms."""
    mol = msm.convert(system, to_form="rdkit.Mol", structure_indices=0)
    heavy = Chem.RemoveHs(mol)
    if [a.GetIdx() for a in mol.GetAtoms() if a.GetAtomicNum() > 1] != list(
        range(heavy.GetNumAtoms())
    ):
        raise ValueError("Changed heavy atom ordering")
    return {
        "inchikey": Chem.MolToInchiKey(heavy),
        "smiles": Chem.MolToSmiles(heavy),
        "atoms": [[a.GetSymbol(), a.GetFormalCharge()] for a in mol.GetAtoms()],
        "bonds": sorted(
            [*sorted((b.GetBeginAtomIdx(), b.GetEndAtomIdx())), str(b.GetBondType())]
            for b in mol.GetBonds()
        ),
    }


def _replay(root):
    pins, records, data = _open_inputs(root)
    evaluator = PoseEvaluator(phmt.io.load_json(root / "prepared/disk.json"))
    receptors = {
        pdb: (
            prior._read_length(data[pdb]["coordinates"], "coordinates"),
            data[pdb]["oxygen"],
        )
        for pdb in ("1HCK", "1HCL")
    }
    ledger = {}
    for code in transfer._panel():
        meta = data[code]["prepared"]
        name = "prepared/" + meta["file"]
        source = msm.h5msm.read(cdk._checked(root / name, pins[name]))
        transfer._check_pose(source, meta)
        raw = cdk._values(msm.get(source, coordinates=True))
        graph = _graph(source)
        if (
            meta["embedded_conformer_count"] != 4
            or meta["inchikey"] != graph["inchikey"]
        ):
            raise ValueError(f"Unexpected conformers for {code}")
        coords = [raw]
        files = {}
        for arm in placement._ARMS:
            row = records[arm][code]
            path = f"freeze/{arm}/{code}.h5msm"
            system = msm.h5msm.read(root / path)
            if (
                _graph(system) != graph
                or row["inchikey"] != graph["inchikey"]
                or row["smiles"] != graph["smiles"]
                or row["ccd_atoms"] != records["original"][code]["ccd_atoms"]
            ):
                raise ValueError(f"Changed atom or state identity in {path}")
            coords.append(cdk._values(msm.get(system, coordinates=True)))
            screen, metrics = cdk._screen(
                system, evaluator, receptors, donorless=code == "LZM"
            )
            actual = {**screen, "measurements": metrics}
            if (
                any(value != row[key] for key, value in actual.items())
                or screen["disk"] != ["matched"] * cdk._COUNT
                or transfer._choices(actual) != row["inspection"]
            ):
                raise ValueError(f"Transfer screen changed in {path}")
            files[arm] = {
                "pose_sha256": pins[path],
                "coordinates_sha256": tilt._coordinates(system, row),
                "inspection": row["inspection"],
            }
            print(code, arm, len(row["inspection"]["order"]), flush=True)
        ledger[code] = {
            "graph": graph,
            "ccd_atoms": records["original"][code]["ccd_atoms"],
            "max_conformer_error": conformers._check_assignment(
                raw[:4], np.stack(coords)
            ),
            "files": files,
        }
    return {"manifest": _MANIFEST, "plan": _PLAN, "panel": ledger}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    with (
        ackredit.session("CDK2 fixed inputs"),
        ackredit.capture("replay") as capture,
        phmt.attribution(),
        ackredit.scope("devtools.check_cdk2_fixed_inputs"),
    ):
        report = _replay(args.archive)
        tilt._credit_molsysmt("transfer screen and conformer identity")
        key = "pharmacophoremt:comparison:software:rdkit:" + rdkit.__version__
        ackredit.register_item(
            id=key,
            type="software",
            title="RDKit: Open-source cheminformatics",
            version=rdkit.__version__,
            url="https://www.rdkit.org",
        )
        ackredit.track_item(
            key, roles=["executed_software"], context={"operation": "graph"}
        )
    (args.output / "attribution.json").write_text(capture.attribution.to_json() + "\n")
    path = args.output / "inputs.json"
    cdk._write(path, report)
    print(sha256(path.read_bytes()).hexdigest(), "inputs.json")


if __name__ == "__main__":
    main()
