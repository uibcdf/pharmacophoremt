"""Fixed-thiolactose geometric test in PHMT #206. Numerical lengths are in nm."""

import argparse
import json
from importlib.metadata import version
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np
from molsysmt.native import Structures
from rdkit import Chem
from scipy.spatial.distance import cdist

import pharmacophoremt as phmt
from devtools.galectin_contact_series import _digest, _load
from devtools.galectin_hydration_sites import _CONTACTS, _LABELS, _TRACE, _images
from devtools.galectin_ligand_controls import (
    _ALPHA,
    _ARMS,
    _CORE,
    _TIP,
    _fit,
    _lobes,
    _panel,
    _seed,
)
from devtools.galectin_water_paths import _LIGAND, _OXYGENS, _map_graph, _nm, _require
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.interaction_site import InteractionSite
from pharmacophoremt.interaction_site.shape import Sphere
from pharmacophoremt.screening import PoseEvaluator

_FRAMES = list(range(21, 33))
_ARG = [[496, 507, 19261], [497, 509, 19261]]
_BRIDGE = [19261, 19262, 2249]
_TRP = [[8926, 8927, 2249], [8929, 8930, 8926], [1104, 1115, 8929]]
_TARGET = 19261
_CORE_MAP = {int(i): j for j, i in enumerate(_CORE)}


def _angle(a, b):
    cos = np.sum(a * b, axis=-1) / (
        np.linalg.norm(a, axis=-1) * np.linalg.norm(b, axis=-1)
    )
    return np.degrees(np.arccos(np.clip(cos, -1, 1)))


def _geometry(d, h, a):
    return np.linalg.norm(h - a, axis=-1), _angle(d - h, a - h)


def _passes(distance, angle):
    return (distance < 0.25) & (angle > 120)


def _direction_error(lobes, vectors):
    # Assign both hydrogens to distinct ideal directions of the SAME atom.
    angles = _angle(lobes[:, :, None], vectors[:, None])
    return np.minimum(
        np.maximum(angles[:, 0, 0], angles[:, 1, 1]),
        np.maximum(angles[:, 0, 1], angles[:, 1, 0]),
    )


def _radii(system):
    values = _nm(msm.physchem.get_atomic_radius(system, definition="vdw"))
    _require(np.isfinite(values).all() and values.min() > 0, "Incomplete radii")
    return np.round(values, 7)


def _parent(root, sample):
    _require(
        _digest(sample / "trace.npz") == _TRACE and _digest(_LABELS) == _CONTACTS,
        "Changed source",
    )
    source, xyz, box = _load(root, sample)
    _, system, axis, keys, _ = _map_graph(root, source, xyz, box, periodic=True)
    records = json.loads(_LABELS.read_text())["frames"]
    whole, _ = _images(xyz, box, xyz[29, 2249])
    radii = _radii(source)
    hydrogens = np.array([k[2] == "H" for k in keys])
    result = msm.interactions.hbonds.get_hbonds(
        system,
        selection=_LIGAND,
        selection_2=list(range(2230)) + list(range(2275, len(axis))),
        selection_mode="between",
        method="baker_hubbard",
        pbc=True,
    )
    np.testing.assert_array_equal(result.evaluated_structure_indices, np.arange(41))
    bonds = {i: [] for i in _FRAMES}
    for i, j in zip(
        result.occurrence_structures, result.occurrence_relations, strict=True
    ):
        if i in bonds:
            p = {
                a["role"]: int(axis[a["atom_indices"].item()])
                for a in result.relation(j)["participants"]
            }
            bonds[i].append([p[r] for r in ("donor", "hydrogen", "acceptor")])
    rows = {}
    for i in _FRAMES:
        x = whole[i]
        paths = records[i]["paths"]
        direct = sorted(t for t in bonds[i] if min(t) < 2230)
        water = sorted(t for t in bonds[i] if max(t) >= 2275)
        for d, h, a in direct + water:
            _require(_passes(*_geometry(x[d], x[h], x[a])), "Check contact image")
        arg = [bool(_passes(*_geometry(x[d], x[h], x[a]))) for d, h, a in _ARG]
        retained = all(arg) and _BRIDGE in water
        _require(
            retained == all([_BRIDGE, b] in paths for b in _ARG) == (i not in (30, 31)),
            "Arg144 control",
        )
        trp = all(_passes(*_geometry(x[d], x[h], x[a])) for d, h, a in _TRP)
        _require(trp == (_TRP in paths), "Trp181 control")
        rows[i] = dict(
            time_ps=records[i]["time_ps"],
            direct=direct,
            water=water,
            retained=retained,
            trp=trp,
            arg_to_water=arg,
            hydroxyl_donations=[t for t in direct + water if t[1] == 2273],
        )
    return whole, box, radii, hydrogens, rows


def _transfer(core, xyz):
    arm = xyz[:, _ALPHA:]
    mobile = np.concatenate((xyz[0, :_ALPHA], arm.reshape(-1, 3)))
    ref = mobile.copy()
    ref[:_ALPHA] = core
    moved, error = _fit(ref, mobile)
    out = xyz.copy()
    out[:, :_ALPHA] = core
    out[:, _ALPHA:] = moved[_ALPHA:].reshape(arm.shape)
    return out, error


def _contact_roles(triples, donors, acceptors):
    return all(
        (d not in _LIGAND or (_CORE_MAP[d], _CORE_MAP[h]) in donors)
        and (a not in _LIGAND or _CORE_MAP[a] in acceptors)
        for d, h, a in triples
        if 2273 not in (d, h, a)
    ) and all(2273 not in t for t in triples)


def _sterics(mol, xyz, radii, hydrogen, x, env_r, env_h, box, retain):
    # Limit pair matrices to images within reach of the new atoms.
    origin = x[2249]
    arm = xyz[:, _ALPHA:]
    reach = np.linalg.norm(arm - origin, axis=2).max() + 0.5
    _require(
        reach < box[0, 0] / 2 and max(env_r.max(), radii.max()) < 0.25,
        "Check image domain",
    )
    waters = [8926, 8929] + ([_TARGET] if retain else [])
    required = [a for o in waters for a in range(o, o + 3)]
    external = np.array(list(range(2230)) + required)
    # Source unwrapped protein. A close periodic image must not be missed.
    delta = x[external] - origin
    mic = delta - np.rint(delta / np.diag(box)) * np.diag(box)
    keep = np.linalg.norm(mic, axis=1) <= reach
    ids = external[keep]
    env = origin + mic[keep]
    external_r = env_r[ids]
    external_h = env_h[ids]
    topological = Chem.GetDistanceMatrix(mol)
    atom = np.arange(_ALPHA, len(radii))
    out = {}
    for is_h in (False, True):
        matrices = []
        for side in ("external", "internal"):
            if side == "external":
                pair_h = hydrogen[atom, None] | external_h[None]
                mask = pair_h == is_h
                total = radii[atom, None] + external_r
                dist = cdist(arm.reshape(-1, 3), env).reshape(
                    len(arm), len(atom), len(env)
                )
            else:
                pair_h = hydrogen[atom, None] | hydrogen[None]
                mask = (
                    (pair_h == is_h)
                    & (topological[atom] > 3)
                    & (np.arange(len(radii))[None] < atom[:, None])
                )
                total = radii[atom, None] + radii
                dist = np.linalg.norm(arm[:, :, None] - xyz[:, None], axis=-1)
            score = dist if is_h else dist / total
            valid = np.where(mask, score, np.inf).reshape(len(arm), -1)
            index = valid.argmin(axis=1)
            arm_id, neighbor = np.unravel_index(index, mask.shape)
            labels = (
                ids[neighbor]
                if side == "external"
                else np.where(
                    neighbor < _ALPHA,
                    _CORE[np.minimum(neighbor, _ALPHA - 1)],
                    -neighbor,
                )
            )
            matrices.append(
                np.column_stack(
                    (
                        valid.min(axis=1),
                        atom[arm_id],
                        labels,
                        dist[np.arange(len(arm)), arm_id, neighbor],
                    )
                )
            )
        a, b = matrices
        out["hydrogen" if is_h else "heavy"] = np.where(
            (a[:, 0] < b[:, 0])[:, None], a, b
        )
    # Other explicit waters are reported separately and never silently removed.
    other = _OXYGENS[~np.isin(_OXYGENS, [8926, 8929, _TARGET])]
    other = other[np.linalg.norm(x[other] - origin, axis=1) <= reach]
    o = other[:, None] + np.arange(3)
    d = cdist(arm.reshape(-1, 3), x[o].reshape(-1, 3)).reshape(
        len(arm), len(atom), len(other), 3
    )
    cutoff = np.where(
        hydrogen[atom, None, None] | env_h[o],
        0.13,
        0.8 * (radii[atom, None, None] + env_r[o]),
    )
    overlap = (d < cutoff).any(axis=(1, 3))
    out["other_waters"] = overlap.sum(axis=1)
    return out, other, overlap


def _metrics(xyz, x, lobes, tip):
    center = xyz[:, tip]
    distance, angle = _geometry(x[[496, 497]], x[[507, 509]], center[:, None])
    vectors = x[[507, 509]] - center[:, None]
    return dict(
        to_water=np.linalg.norm(center - x[_TARGET], axis=-1),
        ha=distance,
        dha=angle,
        error=_direction_error(lobes, vectors),
        reversed_error=_direction_error(-lobes, vectors),
    )


def _criteria(
    data, role, required, retention=False, scale=0.80, angle=45, reverse=False
):
    clear = (data["heavy"][:, 0] >= scale) & (data["hydrogen"][:, 0] >= 0.13)
    gates = {"contacts": np.full(len(clear), required, dtype=bool)}
    if not retention:
        gates.update(
            near=data["to_water"] <= 0.12,
            acceptor=np.full(len(clear), role, dtype=bool),
            both_donors=_passes(data["ha"], data["dha"]).all(axis=1),
            two_directions=(
                data["reversed_error" if reverse else "error"] <= angle
                if role
                else np.zeros(len(clear), dtype=bool)
            ),
        )
    gates["clear"] = clear
    gates["no_extra_water"] = data["other_waters"] == 0
    return gates


def _counts(gates):
    active = True
    out = {}
    for name, mask in gates.items():
        active = active & mask
        out[name] = int(active.sum())
    return out


def _example(gates, distance):
    depth = np.logical_and.accumulate(list(gates.values())).sum(axis=0)
    eligible = np.flatnonzero(depth == depth.max())
    if depth.max() == len(gates):
        return int(eligible[0])
    return int(eligible[np.argmin(distance[eligible])])


def _probe(system, x, positions, j, tip, role):
    model = phmt.Pharmacophore()
    model.add_interaction_site(
        InteractionSite(
            Sphere(puw.quantity(x[_TARGET], "nm"), "0.12 nm"),
            "hb acceptor",
            essential=True,
        )
    )
    result = PoseEvaluator(model).evaluate(system, selection=[tip], structure_index=j)
    expected = role and np.linalg.norm(positions[j, tip] - x[_TARGET]) <= 0.12
    _require(
        result["status"] == ("matched" if expected else "not_matched"),
        "Positional assignment differs",
    )
    if expected:
        _require(result["assignments"][0]["atom_indices"] == [tip], "Wrong acceptor")
    return result


def _compare(
    arm,
    mol,
    system,
    positions,
    x,
    box,
    radii,
    h,
    donors,
    acceptors,
    observation,
    archive,
):
    retain = arm == "methyl"
    tip = _ALPHA if retain else _TIP
    system.structures = Structures(coordinates=puw.quantity(positions, "nm"))
    lobes = _lobes(system, len(positions)) if arm == "amide" else None
    atom_h = np.array([a.GetAtomicNum() == 1 for a in mol.GetAtoms()])
    vdw = _radii(system)
    data, other, overlap = _sterics(
        mol, positions, vdw, atom_h, x, radii, h, box, retain
    )
    if not retain:
        # The physical negative has no acceptor at X. Keep its geometric
        # reach and donor tests, but never invent directions on a carbon.
        if lobes is None:
            center = positions[:, tip]
            ha, dha = _geometry(x[[496, 497]], x[[507, 509]], center[:, None])
            data.update(
                ha=ha, dha=dha, to_water=np.linalg.norm(center - x[_TARGET], axis=1)
            )
        else:
            data.update(_metrics(positions, x, lobes, tip))
    role = tip in acceptors
    keep = observation["trp"] and _contact_roles(
        observation["direct"], donors, acceptors
    )
    keep = keep and (not retain or observation["retained"])
    gates = _criteria(data, role, keep, retention=retain)
    distance = np.linalg.norm(positions[:, tip] - x[_TARGET], axis=1)
    j = _example(gates, distance)
    margin = {}
    for scale in (0.75, 0.8, 0.85):
        for angle in (30, 45, 60) if role else (45,):
            c = _counts(_criteria(data, role, keep, retain, scale, angle))
            margin[f"{scale}/{angle}"] = [c["clear"], c["no_extra_water"]]
    conflicts = other[overlap[j]].tolist()
    # A displaced water may already have a different contact to the parent.
    # These are risks in a rigid transfer, not observed losses in an analogue.
    at_risk = [
        t for t in observation["water"] if max(t[0], t[2]) in conflicts or t[1] == 2273
    ]
    info = dict(
        counts=_counts(gates),
        independent_counts={name: int(mask.sum()) for name, mask in gates.items()},
        example=j,
        other_water_conflicts=conflicts,
        incidental_contacts_at_risk=at_risk,
        removed_water_contacts=[]
        if retain
        else [t for t in observation["water"] if _TARGET <= max(t) < _TARGET + 3],
        sensitivity=margin,
        example_data={k: np.round(d[j], 8).tolist() for k, d in data.items()},
    )
    if role:
        info["reversed"] = _counts(_criteria(data, role, keep, reverse=True))
        info["role_removed"] = _counts(_criteria(data, False, keep))
    if archive is not None:
        # Validate the illustrative conformer and the closest approach
        # with the public fixed-pose evaluator.
        info["checks"] = {
            str(k): _probe(system, x, positions, k, tip, role)
            for k in sorted({j, int(np.argmin(distance))})
        }
        info["positional_check"] = {k: v["status"] for k, v in info["checks"].items()}
        archive.update({f"{arm}_{k}": v for k, v in data.items()})
        archive[arm + "_arm"] = positions[:, _ALPHA:]
        archive[arm + "_radii"] = vdw
        archive[arm + "_is_h"] = atom_h
        if role:
            archive["lobes"] = lobes
    return info


def _ligands(inputs, parent_data, out):
    xyz, boxes, radii, h, rows = parent_data
    parent = Chem.SDMolSupplier(str(inputs / "thiolactose.sdf"), removeHs=False)[0]
    _require(
        [a.GetIdx() for a in parent.GetAtomWithIdx(19).GetNeighbors()] == [2, 43],
        "O8x axis",
    )
    archive = {
        "core": xyz[29, _CORE],
        "arg": xyz[29, [496, 507, 497, 509]],
        "water": xyz[29, _TARGET],
    }
    report = dict(source_indices=_CORE.tolist(), parent=rows, arms={})
    full = {}
    for arm in _ARMS:
        mol = _seed(parent, xyz[29, _CORE], arm)
        system, xyz0, torsions, donors, acceptors = _panel(mol, arm)
        archive[arm + "_angles"] = torsions
        graph = Chem.MolToSmiles(Chem.RemoveHs(mol))
        table = dict(
            smiles=graph,
            elements=[a.GetSymbol() for a in mol.GetAtoms()],
            n_conformations=len(torsions),
            donors=sorted(donors),
            acceptors=sorted(acceptors),
            frames={},
        )
        report["arms"][arm] = table
        (out / f"{arm}.sdf").write_text(
            Chem.MolToMolBlock(mol, forceV3000=True) + "$$$$\n"
        )
        bank = []
        for i in _FRAMES:
            positions, error = _transfer(xyz[i, _CORE], xyz0)
            np.testing.assert_allclose(
                positions[:, :_ALPHA] - xyz[i, _CORE], 0, atol=1e-10, rtol=0
            )
            _require(
                np.isfinite(positions).all() and error < 0.03, "Check local transfer"
            )
            bank.append(positions)
            info = _compare(
                arm,
                mol,
                system,
                positions,
                xyz[i],
                boxes[i],
                radii,
                h,
                donors,
                acceptors,
                rows[i],
                archive if i == 29 else None,
            )
            info["anchor_residual_nm"] = round(error, 8)
            table["frames"][i] = info
        full[arm] = np.stack(bank)
        print(
            arm,
            table["frames"][29]["counts"],
            "example",
            table["frames"][29]["example"],
            flush=True,
        )
    full.update(frame_indices=_FRAMES, env_radii=radii, env_hydrogens=h)
    np.savez_compressed(out / "conformations.npz", **full)
    np.savez_compressed(
        out / "geometry.npz",
        **{
            k: (np.round(v, 8) if v.dtype.kind == "f" else v)
            for k, v in archive.items()
        },
    )
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("inputs", "sample", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--unit", choices=("nm", "angstrom"), default="nm")
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    units = [args.unit, "ps", "radians", "K", "kJ/mol", "kJ/mol/nm", "1/ps"]
    with (
        puw.context(standard_units=units),
        ackredit.session("Gal3 O8x comparison"),
        ackredit.capture("Ligand geometry") as capture,
        phmt.attribution(),
    ):
        report = _ligands(args.inputs, _parent(args.inputs, args.sample), out)
    checks = {arm: a["frames"][29].pop("checks") for arm, a in report["arms"].items()}
    versions = {
        name: version(name)
        for name in (
            "pharmacophoremt",
            "molsysmt",
            "rdkit",
            "openmm",
            "numpy",
            "pyunitwizard",
            "scipy",
            "ackredit",
        )
    }
    run = dict(
        unit=args.unit,
        driver_sha256=_digest(Path(__file__)),
        checks=checks,
        versions=versions,
        attribution=json.loads(capture.attribution.to_json()),
    )
    report.update(
        case="galectin_ligand_extension_20261229",
        original_sha256=_TRACE,
        observations_sha256=_CONTACTS,
        anchor=29,
        replica="galectin-203-a",
    )
    for name, data in (("run", run), ("results", report)):
        (out / f"{name}.json").write_text(
            json.dumps(data, allow_nan=False, sort_keys=True) + "\n"
        )


if __name__ == "__main__":
    main()
