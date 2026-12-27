"""Opt-in CDK2 transfer control for the two donor inspection orders.

See devguide/pose_inspection_plan.md for the fixed panel and inspection budgets.
Only readback uses crystal complexes. Array arithmetic uses angstroms
except at the original ring-centering boundary, which uses nanometers.
"""

import argparse
import json
import runpy
from hashlib import sha256
from pathlib import Path

import ackredit
import gemmi
import molsysmt as msm
import numpy as np
from rdkit import Chem
from rdkit.Chem.rdMolAlign import CalcRMS

import pharmacophoremt as phmt
from devtools import prepare_l99a_candidate_poses as preparation
from devtools.l99a_site_placement import pose_coordinate_digest
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.interaction_site import InteractionSite
from pharmacophoremt.interaction_site.shape import Disk
from pharmacophoremt.modeler import get_features
from pharmacophoremt.screening import PoseEvaluator

_SOURCES = (
    Path(__file__).resolve().parents[1] / "tests/data/cdk2_inspection/sources.tsv"
)
_PANEL = {
    "CMG": ("1E1V", "A", 401),
    "NW1": ("1E1X", "A", 401),
    "ZIP": ("2EXM", "A", 400),
    "OLO": ("1W0X", "C", 1299),
}
# Same three archived preparation functions as the polar T4 pilot.
_HELPERS = {
    "run_state_alternates.py": "9119b635e2068d3a699f390e39672a02cd9c391963bbf4e48a00f26f8ee55467",
    "run_ring_centered_matrix.py": "f913c8ebdbe9229d784e39535771660109043bef47d41aa5e3747a7b5c457146",
    "run_ring_oriented_matrix.py": "6e6534c984eccc92123173ebb359b18469cbcbaa6e4d242e793fae157f466569",
}
_COUNT = 96
_BUDGETS = (1, 5)


def _checked(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Digest mismatch for {path.name}")
    return path


def _input(root, relative, sources=_SOURCES):
    (digest,) = [
        line.split()[2]
        for line in sources.read_text().splitlines()
        if line.split()[3] == relative
    ]
    return _checked(root / relative, digest)


def _helper(root, name, operation):
    path = _checked(root / "helpers" / name, _HELPERS[name])
    namespace = runpy.run_path(str(path))
    if operation == "ccd_graph":
        # Extend the lookup in this private execution of the pinned reader.
        # LZM has a nitrile. Keep its original bond order and identity check.
        namespace["_BOND_ORDERS"]["TRIP"] = Chem.BondType.TRIPLE
    return namespace[operation]


def _write(path, result):
    path.write_text(
        json.dumps(result, sort_keys=True, allow_nan=False, indent=2) + "\n"
    )


def _angstrom(values):
    return puw.quantity(np.ascontiguousarray(values), "angstrom")


def _values(quantity):
    values = np.asarray(puw.get_value(quantity, to_unit="angstrom"))
    if not np.isfinite(values).all():
        raise ValueError("Nonfinite measurement")
    return values


def _record(values, field):
    return puw.QuantityRecord.from_quantity(
        puw.quantity(values, "angstrom"), field=field, unit="angstrom"
    ).to_dict()


def _chain(root, pdb, chain="A", *, sources=_SOURCES):
    path = _input(root, f"pdb/{pdb}.cif", sources)
    (model,) = gemmi.read_structure(str(path))
    return model[chain]


def _atoms(chain):
    return [
        (r.seqid.num, r.name, a.name, a.element.name, list(a.pos))
        for r in chain
        if r.het_flag == "A"
        for a in r
        if not a.is_hydrogen() and a.altloc in ("\0", "A")
    ]


def _core(chain):
    ca = [
        (i, gemmi.find_tabulated_residue(res).one_letter_code, p)
        for i, res, name, _, p in _atoms(chain)
        if name == "CA" and 70 <= i <= 100
    ]
    if [i for i, _, _ in ca] != list(range(70, 101)) or "".join(
        res for _, res, _ in ca
    ) != "IHTENKLYLVFEFLHQDLKKFMDASALTGIP":
        raise ValueError("Unexpected CDK2 alignment atoms")
    return np.asarray([p for _, _, p in ca])


def _transfer(chain, target, points):
    # Move coordinates with the protein. Only C-alpha atoms enter the fit.
    indices = list(range(len(target)))
    mobile = _angstrom(np.vstack((_core(chain), points))[None])
    aligned = msm.structure.least_rmsd_fit(
        mobile,
        selection_fit=indices,
        reference_molecular_system=_angstrom(target[None]),
        reference_selection_fit=indices,
        num_threads=1,
    )
    fitted = _values(aligned)[0]
    error = np.sqrt(np.mean(np.sum((fitted[indices] - target) ** 2, axis=1)))
    return fitted[len(target) :], _record(float(error), "rmsd")


def _graph(root, code, ccd_graph, *, sources=_SOURCES):
    path = _input(root, f"ccd/{code}.cif", sources)
    block = gemmi.cif.read(str(path)).sole_block()
    descriptors = block.find("_pdbx_chem_comp_descriptor.", ["type", "descriptor"])
    (key,) = [r.str(1) for r in descriptors if r.str(0) == "InChIKey"]
    molecule = ccd_graph(path, key)
    if Chem.GetFormalCharge(molecule) or molecule.GetNumConformers():
        raise ValueError("Expected a neutral coordinate-free graph")
    return molecule, key


def _query(primary, output):
    (atp,) = [r for r in primary if r.name == "ATP" and r.seqid.num == 400]
    ring = np.array(
        [list(atp.sole_atom(name).pos) for name in "N1 C2 N3 C4 C5 C6".split()]
    )
    center = ring.mean(axis=0)
    normal = np.linalg.svd(ring - center)[2][-1]
    shape = Disk(
        center=_angstrom(center), normal=normal, radius=puw.quantity(4.0, "angstrom")
    )
    query = phmt.Pharmacophore(name="CDK2 ATP six-membered ring")
    query.add_interaction_site(InteractionSite(features=["aromatic ring"], shape=shape))
    path = output / "disk.json"
    phmt.io.to_json(query, path)
    center_nm = puw.get_value(_angstrom(center), to_unit="nm")
    return PoseEvaluator(phmt.io.load_json(path)), center_nm, normal


def _distances(points, protein):
    return _values(
        msm.structure.get_distances(
            _angstrom(points),
            molecular_system_2=_angstrom(protein[None]),
            selection_2="all",
            structure_indices_2=[0] * len(points),
            pbc=False,
            num_threads=1,
        )
    )


def _orders(primary, secondary):
    """A veto is None. An empty set is a completed match without a contact."""
    shared, other, either, fallback = [], [], [], []
    for i, (left, right) in enumerate(zip(primary, secondary, strict=True)):
        if left is None:
            continue
        right = set() if right is None else right
        if left or right:
            either.append(i)
            (shared if left & right else other).append(i)
        else:
            fallback.append(i)
    return {"shared": shared + other + fallback, "either": either + fallback}


def _contacts(matched, donors, distances):
    if (
        distances.shape != (len(matched), len(donors))
        or not np.isfinite(distances).all()
    ):
        raise ValueError("Incomplete donor distances")
    return [
        {d for d, x in zip(donors, row, strict=True) if 2.5 <= x <= 3.5} if ok else None
        for ok, row in zip(matched, distances, strict=True)
    ]


def _screen(system, evaluator, receptors, *, donorless=False):
    xyz = _values(msm.get(system, coordinates=True))
    heavy = msm.select(system, selection='atom_type != "H"')
    features = get_features(system, chemical_state="reference", features=["hb donor"])
    pairs = [list(map(int, f["atom_indices"])) for f in features["features"]]
    donors = sorted({d for d, _ in pairs})
    if (not donors) != donorless or any(
        d not in heavy
        or h in heavy
        or d not in msm.get(system, element="atom", selection=[h], bonded_atoms=True)[0]
        for d, h in pairs
    ):
        raise ValueError("Expected explicit donor-hydrogen pairs")
    disk = [
        evaluator.evaluate(system, structure_index=i, pose_id=i)["status"]
        for i in range(_COUNT)
    ]
    if set(disk) - {"matched", "not_matched"}:
        raise ValueError("Incomplete aromatic disk screen")
    sets, metrics = {}, {}
    for pdb, (protein, oxygen) in receptors.items():
        minimum = _distances(xyz[:, heavy], protein).min(axis=(1, 2))
        matched = (np.asarray(disk) == "matched") & (minimum >= 1.2)
        distance = (
            _distances(xyz[:, donors], protein[[oxygen]])[:, :, 0]
            if donors
            else np.empty((_COUNT, 0))
        )
        sets[pdb] = _contacts(matched, donors, distance)
        metrics[pdb] = {
            "minimum": _record(minimum, "minimum"),
            "donor_distances": _record(distance, "donor_distances"),
        }
    orders = _orders(sets["1HCK"], sets["1HCL"])
    return {
        "coordinates_sha256": pose_coordinate_digest(xyz),
        "pairs": pairs,
        "disk": disk,
        "contacts": {
            p: [None if s is None else sorted(s) for s in rows]
            for p, rows in sets.items()
        },
        "orders": orders,
        "choices": {
            k: {str(n): order[:n] for n in _BUDGETS} for k, order in orders.items()
        },
    }, metrics


def _select(root, output, *, panel=_PANEL, sources=_SOURCES, donorless=()):
    primary = _chain(root, "1HCK", sources=sources)
    target = _core(primary)
    evaluator, center_nm, normal = _query(primary, output)
    receptors, diagnostics = {}, {}
    for pdb in ("1HCK", "1HCL"):
        chain = _chain(root, pdb, sources=sources)
        atoms = _atoms(chain)
        if len(atoms) != 2366 or len({tuple(a[:3]) for a in atoms}) != len(atoms):
            raise ValueError(f"Unexpected heavy atoms in {pdb}")
        (oxygen,) = [i for i, a in enumerate(atoms) if a[:4] == (81, "GLU", "O", "O")]
        coords = np.array([a[-1] for a in atoms])
        if pdb == "1HCL":
            coords, diagnostics["secondary_fit"] = _transfer(chain, target, coords)
        receptors[pdb] = coords, oxygen
        diagnostics[pdb] = {
            "atoms": [a[:4] for a in atoms],
            "oxygen": oxygen,
            "coordinates": _record(coords, "coordinates"),
        }
    ccd_graph = _helper(root, "run_state_alternates.py", "ccd_graph")
    center = _helper(root, "run_ring_centered_matrix.py", "ring_centered")
    orient = _helper(root, "run_ring_oriented_matrix.py", "orient_around_ring")
    rotations, offsets, schedule = preparation._pose_schedule()
    (output / "schedule.json").write_text(schedule)
    orders = {"sources_sha256": sha256(sources.read_bytes()).hexdigest(), "panel": {}}
    for code in panel:
        graph, key = _graph(root, code, ccd_graph, sources=sources)
        prepared = preparation._prepare({}, graph, key, rotations, offsets, output)
        if (
            prepared["embedded_conformer_count"] != 4
            or prepared["pose_count"] != _COUNT
        ):
            raise ValueError(f"Incomplete {code} conformers")
        relative = msm.h5msm.read(output / prepared["file"])
        centered, placement = center(relative, center_nm, np.zeros(3), 4, _COUNT)
        oriented, rotation = orient(centered, placement, normal)
        path = output / f"{code}.h5msm"
        msm.convert(oriented, to_form=str(path))
        system = msm.h5msm.read(path)
        if list(msm.get(system, structure_id=True)) != list(map(str, range(_COUNT))):
            raise ValueError("Unexpected pose order")
        row, metrics = _screen(
            system, evaluator, receptors, donorless=code in donorless
        )
        orders["panel"][code] = {
            "inchikey": key,
            "smiles": Chem.MolToSmiles(graph),
            "ccd_atoms": [a.GetProp("ccd_atom_id") for a in graph.GetAtoms()],
            **row,
        }
        diagnostics[code] = {
            "prepared": prepared,
            "placement": placement,
            "rotation": rotation,
            "measurements": metrics,
        }
        print(code, row["pairs"], row["choices"], flush=True)
    _write(output / "diagnostics.json", diagnostics)
    _write(output / "orders.json", orders)


def _prefix(order, rmsds):
    hits = [i for i in order if rmsds[i] <= 2.0]
    return {
        "indices": order,
        "recovered": hits,
        "count": len(hits),
        "first_recovery_rank": 1 + order.index(hits[0]) if hits else None,
        "best": _record(min(rmsds[i] for i in order), "rmsd") if order else None,
    }


def _reference(
    root, selection, code, position, row, target, ccd_graph, *, sources=_SOURCES
):
    """Check pose identity, then transfer the crystal ligand with its protein."""
    pdb, chain_id, number = position
    system = msm.h5msm.read(selection / f"{code}.h5msm")
    xyz = _values(msm.get(system, coordinates=True))
    if pose_coordinate_digest(xyz) != row["coordinates_sha256"]:
        raise ValueError(f"Unexpected placements for {code}")
    generated = Chem.RemoveHs(msm.convert(system, to_form="rdkit.Mol"))
    graph, key = _graph(root, code, ccd_graph, sources=sources)
    names = [a.GetProp("ccd_atom_id") for a in graph.GetAtoms()]
    if (
        key != row["inchikey"]
        or Chem.MolToInchiKey(generated) != key
        or names != row["ccd_atoms"]
        or [c.GetId() for c in generated.GetConformers()] != list(range(_COUNT))
    ):
        raise ValueError(f"Changed ligand identity or structure order for {code}")
    chain = _chain(root, pdb, chain_id, sources=sources)
    (residue,) = [r for r in chain if r.name == code and r.seqid.num == number]
    heavy = [a for a in residue if not a.is_hydrogen()]
    atoms = {a.name: a for a in heavy}
    if (
        len(heavy) != len(atoms)
        or set(atoms) != set(names)
        or any(a.altloc != "\0" or a.occ != 1 for a in heavy)
        or [atoms[n].element.name for n in names]
        != [a.GetSymbol() for a in graph.GetAtoms()]
    ):
        raise ValueError(f"Ambiguous crystal atom correspondence for {code}")
    aligned, fit = _transfer(chain, target, [list(atoms[n].pos) for n in names])
    ref = Chem.Conformer(len(names))
    ref.SetPositions(np.ascontiguousarray(aligned))
    graph.AddConformer(ref)
    rmsds = [CalcRMS(generated, graph, prbId=i) for i in range(_COUNT)]
    if not np.isfinite(rmsds).all():
        raise ValueError(f"Incomplete RMSDs for {code}")
    return aligned, fit, rmsds


def _readback(root, selection, digest, output):
    frozen = json.loads(_checked(selection / "orders.json", digest).read_bytes())
    if frozen["sources_sha256"] != sha256(_SOURCES.read_bytes()).hexdigest() or set(
        frozen["panel"]
    ) != set(_PANEL):
        raise ValueError("Unexpected CDK2 cohort")
    target = _core(_chain(root, "1HCK"))
    ccd_graph = _helper(root, "run_state_alternates.py", "ccd_graph")
    results = {}
    for code, (pdb, chain_id, number) in _PANEL.items():
        row = frozen["panel"][code]
        aligned, fit, rmsds = _reference(
            root, selection, code, (pdb, chain_id, number), row, target, ccd_graph
        )
        eligible = sorted(row["orders"]["shared"])
        if (
            sorted(row["orders"]["either"]) != eligible
            or len(set(eligible)) != len(eligible)
            or any(
                row["choices"][k][str(n)] != order[:n]
                for k, order in row["orders"].items()
                for n in _BUDGETS
            )
        ):
            raise ValueError(f"Unpaired orders for {code}")
        results[code] = {
            "reference": pdb,
            "calpha_fit": fit,
            "aligned_coordinates": _record(aligned, "coordinates"),
            "rmsds": _record(rmsds, "rmsd"),
            "generated": _prefix(list(range(_COUNT)), rmsds),
            "eligible": _prefix(eligible, rmsds),
            "methods": {
                k: {
                    "first": _record(rmsds[order[0]], "rmsd") if order else None,
                    "first_recovery_rank": _prefix(order, rmsds)["first_recovery_rank"],
                    "prefixes": {str(n): _prefix(order[:n], rmsds) for n in _BUDGETS},
                }
                for k, order in row["orders"].items()
            },
        }
        print(
            code,
            pdb,
            "best generated",
            min(rmsds),
            "eligible",
            len(eligible),
            "recovered",
            results[code]["eligible"]["recovered"],
            flush=True,
        )
    _write(output / "results.json", {"orders_sha256": digest, "panel": results})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["select", "readback"])
    parser.add_argument("inputs", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--selection", type=Path)
    parser.add_argument("--digest")
    args = parser.parse_args()
    readback = args.operation == "readback"
    if readback != bool(args.selection) or readback != bool(args.digest):
        parser.error("Only readback requires --selection and --digest")
    args.output.mkdir()
    with (
        ackredit.session("CDK2 pose inspection"),
        ackredit.capture(args.operation) as capture,
        phmt.attribution(),
    ):
        if readback:
            _readback(args.inputs, args.selection, args.digest, args.output)
        else:
            _select(args.inputs, args.output)
    (args.output / "attribution.json").write_text(capture.attribution.to_json() + "\n")


if __name__ == "__main__":
    main()
