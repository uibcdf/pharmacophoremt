"""Test observed Tyr and Asp interventions on the six frozen FKBP pairs."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy.spatial.transform import Rotation

from devtools.fkbp12_ensemble import _coordinates, _fit, _sha
from devtools.fkbp_elastic_opening import _relax
from devtools.fkbp_elastic_targets import _paths
from devtools.fkbp_recurrence import _check_inputs
from devtools.fkbp_rotamer_comparison import (
    _COORDINATES,
    _TARGETS,
    _Measure,
    _rotate,
    _system,
    _torsions,
    _tyr,
)
from devtools.fkbp_rotamer_targets import _archive
from devtools.fkbp_transfer import _load

_PRIOR = "d28fc04fdff03401705daec4b2a695edc3c71f9b0d28e2a5d9e759e3b7277051"
_ARMS = ("00", "10", "01", "11")
_BACKGROUNDS = ("blocked", "open")
_RELAX = ("blocked_00", "blocked_11", "placed_11", "open_11")
_OMEGA = (("N", "CA", "CB", "CG"), ("CA", "CB", "CG", "OD1"))


def _verify_manifest(root, *, digest=_PRIOR):
    manifest = root / "SHA256SUMS"
    if _sha(manifest) != digest:
        raise ValueError("Changed inherited run manifest")
    for row in manifest.read_text().splitlines():
        digest, path = row.split("  ", 1)
        if _sha(root / path) != digest:
            raise ValueError(f"Changed inherited input at {path}")


def _residue(mapping, atom, name):
    residue, found, _ = mapping["keys"][atom]
    if found != name:
        raise ValueError(f"The selected atom is not in {name}")
    identities = {
        a: i
        for i, (rid, res, a) in enumerate(mapping["keys"])
        if rid == residue and res == name
    }
    return identities


def _regions(system, mapping, target):
    tyr = _residue(mapping, mapping["pairs"][0, 0], "TYR")
    asp = _residue(mapping, target["nearest"][0], "ASP")
    _, tyr_quartets, tyr_fixed = _tyr(system, mapping)
    backbone = {"N", "CA", "C", "O", "OXT", "H", "HN", "HA", "CB"}
    asp_mobile = {index for atom, index in asp.items() if atom not in backbone}
    asp_fixed = [i for i in range(len(mapping["keys"])) if i not in asp_mobile]
    asp_quartets = [[asp[atom] for atom in q] for q in _OMEGA]
    alternate = [*asp_quartets[1][:-1], asp["OD2"]]
    residues = [
        dict(atoms=list(region.values()), anchors=[region[a] for a in ("N", "CA", "C")])
        for region in (tyr, asp)
    ]
    return (tyr_quartets, asp_quartets), (tyr_fixed, asp_fixed), alternate, residues


def _match_background(observed, ref, anchors):
    """Map the open coordinate system back to the blocked pocket axes."""
    rotation, origin, center = _fit(observed[:, anchors], ref[anchors])
    fitted_open = (observed[1] - origin[1]) @ rotation[1] + center
    return (fitted_open - center) @ rotation[0].T + origin[0]


def _placement(coords, goal, regions):
    """Move whole residues using rigid fits of their three peptide anchors."""
    output = coords.copy()
    residuals = []
    for region in regions:
        idx, anchors = region["atoms"], region["anchors"]
        source = coords[anchors]
        target = goal[anchors]
        p, q = source.mean(axis=0), target.mean(axis=0)
        if (
            min(np.linalg.matrix_rank(source - p), np.linalg.matrix_rank(target - q))
            < 2
        ):
            raise ValueError("Cannot fit a collinear backbone triad")
        transform, _ = Rotation.align_vectors(target - q, source - p)
        output[idx] = transform.apply(coords[idx] - p) + q
        residuals.append(
            float(np.sqrt(np.mean(np.sum((output[anchors] - target) ** 2, axis=1))))
        )
    return output, residuals


def _seams(xyz, parent, mapping, regions):
    group = np.full(len(xyz), -1)
    for i, region in enumerate(regions):
        group[region["atoms"]] = i
    edges = mapping["edges"]
    a, b = edges.T
    mask = (group[a] != group[b]) & ((group[a] >= 0) | (group[b] >= 0))
    external = edges[mask]
    before = np.linalg.norm(parent[external[:, 0]] - parent[external[:, 1]], axis=1)
    after = np.linalg.norm(xyz[external[:, 0]] - xyz[external[:, 1]], axis=1)
    return [
        dict(
            atoms=[list(mapping["keys"][i]) for i in edge],
            before_nm=float(p),
            after_nm=float(q),
            change_nm=float(q - p),
        )
        for edge, p, q in zip(external, before, after, strict=True)
    ]


def _effect(rows, name):
    m = {arm: rows[f"{name}_{arm}"].get("clearance_nm") for arm in _ARMS}
    if any(value is None for value in m.values()):
        return None
    return dict(
        tyr_nm=m["10"] - m["00"],
        asp_nm=m["01"] - m["00"],
        joint_nm=m["11"] - m["00"],
        interaction_nm=(m["11"] - m["10"]) - (m["01"] - m["00"]),
    )


def _run_case(template, x, reference, mapping, centers, target, oracle, out, relax):
    out.mkdir()
    bases = [_system(template, coords) for coords in x]
    parent = x[0]
    quartets, fixed, alternate, regions = _regions(bases[0], mapping, target)
    angles = [np.stack([_torsions(system, q) for system in bases]) for q in quartets]
    measure = _Measure(parent, reference, mapping, centers, target)
    models = {}
    expected = {}
    for i, (label, base) in enumerate(zip(_BACKGROUNDS, bases, strict=True)):
        for arm in _ARMS:
            state = base
            request = [angles[j][int(flag)] for j, flag in enumerate(arm)]
            for j, flag in enumerate(arm):
                if int(flag) != i:
                    state = _rotate(state, quartets[j], request[j], fixed[j])
            key = f"{label}_{arm}"
            models[key] = state
            expected[key] = [r.tolist() for r in request]
    np.testing.assert_allclose(
        _coordinates(models["blocked_10"])[0], oracle, rtol=0, atol=1e-9
    )
    destination_asp = angles[1][1].copy()
    destination_asp[-1] = _torsions(bases[1], [alternate])[0]
    models["alternate_11"] = _rotate(
        models["blocked_10"], quartets[1], destination_asp, fixed[1]
    )
    expected["alternate_11"] = [angles[0][1].tolist(), destination_asp.tolist()]
    framed = _match_background(x, reference, mapping["anchors"])
    placement = {}
    for arm in ("00", "11"):
        key = f"placed_{arm}"
        original = _coordinates(models[f"blocked_{arm}"])[0]
        xyz, residual = _placement(original, framed, regions)
        models[key] = _system(template, xyz)
        expected[key] = expected[f"blocked_{arm}"]
        placement[key] = dict(
            triad_rms_nm=residual, seams=_seams(xyz, parent, mapping, regions)
        )
    coords = {key: _coordinates(system)[0] for key, system in models.items()}
    rows = {key: measure(value) for key, value in coords.items()}
    for i, key in enumerate(("blocked_00", "open_11")):
        row = rows[key]
        np.testing.assert_allclose(
            row["tip_nm"], target["tip_nm"][i], atol=1e-9, rtol=0
        )
        np.testing.assert_allclose(
            row["clearance_nm"], target["clearance_nm"][i], atol=1e-9, rtol=0
        )
        if (row["nearest"], row["label"]) != (
            target["nearest"][i],
            target["classes"][i],
        ):
            raise ValueError("Source endpoint changed")
    direct = dict(
        points=rows,
        angles_radians=expected,
        quartets=quartets,
        fixed=fixed,
        placement=placement,
        regions=regions,
        effects={k: _effect(rows, k) for k in _BACKGROUNDS},
    )
    relaxed = {}
    if relax:
        for key in _RELAX:
            print("Relax", out.name, key, flush=True)
            try:
                state, report = _relax(models[key], max_iterations=240)
            except (ValueError, RuntimeError) as error:
                relaxed[key] = dict(
                    status="failed", error=f"{type(error).__name__}: {error}"
                )
                continue
            moved = _coordinates(state)[0]
            coords[f"relaxed_{key}"] = moved
            relaxed[key] = dict(**measure(moved), minimization=report)
    np.savez_compressed(out / "coordinates.npz", **coords)
    return dict(target=target, direct=direct, relaxed=relaxed)


def _run(transfer, original, prior, selection, out, relax):
    _verify_manifest(prior)
    _check_inputs(transfer)
    selected = prior / "selected"
    if _sha(selection) != _TARGETS or _sha(selected / "targets.json") != _TARGETS:
        raise ValueError("Changed target identity")
    targets = json.loads(selection.read_text())
    out.mkdir()
    report = {}
    for entry, item in targets.items():
        path = selected / f"{entry}.npz"
        if _sha(path) != _COORDINATES[entry]:
            raise ValueError("Selected coordinate source changed")
        inputs = _load(path)
        _, kin = _paths(transfer, "nm", entry)
        centers = _load(kin / "models.npz")["directional"]
        with TemporaryDirectory() as tmp:
            template, mapping, _ = _archive(transfer, original, Path(tmp), entry)
        report[entry] = {}
        for name, designation in item["cases"].items():
            target = designation["chosen"]
            if target is None:
                report[entry][name] = None
                continue
            key = f"{entry}-{name}"
            print(key, flush=True)
            previous = _load(prior / "measured" / key / "coordinates.npz")
            x = inputs[name]
            np.testing.assert_allclose(
                x,
                np.stack((previous["parent"], previous["destination"])),
                atol=1e-10,
                rtol=0,
            )
            report[entry][name] = _run_case(
                template,
                x,
                inputs["reference"],
                mapping,
                centers,
                target,
                previous["oracle"],
                out / key,
                relax,
            )
    with (out / "report.json").open("x") as stream:
        print(json.dumps(report, indent=2, allow_nan=False), file=stream)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("transfer", "original", "prior", "selection", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--geometry-only", action="store_true")
    a = parser.parse_args()
    _run(a.transfer, a.original, a.prior, a.selection, a.output, not a.geometry_only)
