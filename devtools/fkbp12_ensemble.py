"""Frozen 2PPP geometry experiment for #194 and #212.

Run with the unmodified ATLAS archive. All projections use supplied atom
identities and explicit X-H coordinates, without perceiving a chemical graph.
"""

import argparse
import hashlib
import json
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
from scipy.spatial import cKDTree

_ATLAS = "df1f6b486579b7c2e9997398cfb3ef70d5f6c747ad091d03357ed887a318bef9"
_SITE = (26, 46, 55, 56, 59, 82, 99)
_PAIRS = ((26, "TYR", "OH", "HH"), (56, "ILE", "N", "HN"), (82, "TYR", "OH", "HH"))


def _sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _coordinates(source):
    import molsysmt as msm

    from pharmacophoremt import pyunitwizard as puw

    return np.asarray(puw.get_value(msm.get(source, coordinates=True), to_unit="nm"))


def _source(folder, *, entry="2ppp_A", site=_SITE, donors=_PAIRS):
    import molsysmt as msm

    src = msm.convert(str(folder / f"{entry}.pdb"), to_form="molsysmt.MolSys")
    ids, residues, names, elements = msm.get(
        src,
        element="atom",
        group_id=True,
        group_name=True,
        atom_name=True,
        atom_type=True,
    )
    keys = list(zip(map(int, ids), residues, names, strict=True))
    count, groups = {"2ppp_A": (1665, 107), "3kz7_A": (1904, 119)}[entry]
    if len(keys) != count or len(set(keys)) != count:
        raise ValueError("Unexpected protein inventory")
    if entry == "2ppp_A" and (60, "GLN", "CA") not in keys:
        raise ValueError("Expected the 2PPP E60Q topology")
    ca = [i for i, key in enumerate(keys) if key[2] == "CA"]
    if [keys[i][0] for i in ca] != list(range(1, groups + 1)):
        raise ValueError("Check chain and residue numbering")
    anchors = [ca[i - 1] for i in site]
    heavy = np.flatnonzero(np.array(elements) != "H")
    pairs = np.array(
        [
            [keys.index((rid, name, x)), keys.index((rid, name, h))]
            for rid, name, x, h in donors
        ]
    )
    edges = np.asarray(msm.get(src, element="bond", bonded_atom_pairs=True), dtype=int)
    present = {frozenset(e) for e in edges}
    if any(frozenset(p) not in present for p in pairs):
        raise ValueError("Missing donor bond")
    return src, dict(
        keys=keys,
        ca=ca,
        anchors=anchors,
        heavy=heavy,
        pairs=pairs,
        edges=edges[np.isin(edges, heavy).all(axis=1)],
    )


def _fit(x, y):
    """Row rotations from the ordered C-alpha correspondences, no reflections."""
    center = x.mean(axis=1, keepdims=True)
    u, s, v = np.linalg.svd((x - center).transpose(0, 2, 1) @ (y - y.mean(axis=0)))
    if np.min(s[:, 1]) <= 1e-8:
        raise ValueError("Ill-defined alignment")
    u[:, :, -1] *= np.sign(np.linalg.det(u @ v))[:, None]
    return u @ v, center, y.mean(axis=0)


def _targets(x, pairs):
    atoms = x[:, pairs[:, 0]]
    bonds = x[:, pairs[:, 1]] - atoms
    lengths = np.linalg.norm(bonds, axis=-1, keepdims=True)
    if not np.isfinite(x).all() or not np.all((lengths > 0.07) & (lengths < 0.14)):
        raise ValueError("Check X-H distances and periodicity")
    return atoms + 0.30 * bonds / lengths


def _project(x, reference, mapping):
    """Preserve coordinates and nearest witnesses before assigning a state."""
    x = np.asarray(x, dtype=float)
    pairs, heavy, anchors = mapping["pairs"], mapping["heavy"], mapping["anchors"]
    t = _targets(x, pairs)
    d = np.linalg.norm(t[:, :, None] - x[:, None, heavy], axis=-1)
    nearest = heavy[d.argmin(axis=2)]
    margins = d.min(axis=2) - 0.12
    fit, origin, offset = _fit(x[:, anchors], reference[anchors])
    targets = (t - origin) @ fit + offset
    protein = (x[:, anchors] - origin) @ fit + offset
    ca = mapping["ca"]
    rot, base, shift = _fit(x[:, ca], reference[ca])
    global_targets = (t - base) @ rot + shift
    return dict(
        targets=targets,
        margins=margins,
        nearest=nearest,
        protein=protein,
        whole=global_targets,
        rotation=fit,
        translation=offset - origin @ fit,
    )


def _native(x, mapping, index, path, *, entry="2PPP"):
    import pharmacophoremt as phmt
    from pharmacophoremt import pyunitwizard as puw

    heavy = mapping["heavy"].tolist()
    pairs = mapping["pairs"].tolist()
    common = dict(
        structure_index=int(index),
        chemical_state="reference",
        selected_atom_indices=sorted(heavy + [p[1] for p in pairs]),
        definition="classical_atomic_formal@1",
        recognition={
            "origin": f"{entry} manually mapped X-H projections, no graph perception"
        },
    )
    sites = []
    for a, h in pairs:
        axis = x[h] - x[a]
        sites.append(
            dict(
                kind="hb donor",
                atom_indices=[a, h],
                center=puw.quantity(x[a], "nm"),
                normal=None,
                direction=puw.quantity(axis / np.linalg.norm(axis), "dimensionless"),
            )
        )
    exclusions = [
        dict(
            kind="included volume",
            atom_indices=[a],
            center=puw.quantity(x[a], "nm"),
            normal=None,
            direction=None,
        )
        for a in heavy
    ]
    result = phmt.modeler.from_receptor_features(
        dict(common, features=sites),
        receptor_profile="donor_aromatic_faces",
        donor_distances=["0.30 nm"],
        aromatic_distances=["0.35 nm"],
        radius="0.05 nm",
        max_hypotheses=1,
        excluded_volume_inventory=dict(common, features=exclusions),
        excluded_volume_radius="0.12 nm",
    )
    if not result["complete"]:
        raise ValueError("Truncated enumeration")
    (model,) = result["models"]
    path.write_text(phmt.io.as_json(model))
    reopened = phmt.io.from_json(path.read_text())
    points = np.array(
        [
            puw.get_value(site.center, to_unit="nm")
            for site in reopened.interaction_sites
        ]
    )
    np.testing.assert_allclose(
        points[:3], _targets(x[None], mapping["pairs"])[0], atol=1e-8
    )
    np.testing.assert_allclose(points[3:], x[heavy], atol=1e-8)
    if [s.metadata["atom_indices"][0] for s in reopened.interaction_sites[3:]] != heavy:
        raise ValueError("Wrong heavy atom map")


def _elastic(src, mapping, out, *, amplitude_A=0.4, witnesses=False):
    import elastnetmt as enm

    net = enm.AnisotropicNetworkModel(
        src,
        selection='atom_name=="CA"',
        structure_index=0,
        cutoff="12 angstrom",
        pbc=False,
    )
    vectors = list(np.eye(3)) + [a + b for a, b in combinations(np.eye(3), 2)]
    coefficients = [(s * v).tolist() for v in vectors for s in (-1, 1)]
    samples = enm.sample_conformations(
        net,
        mode_indices=[0, 2, 5],
        relative_coefficients=coefficients,
        generations=1,
        max_parents=len(coefficients),
        amplitude=f"{amplitude_A} angstrom",
        cluster_radius="0.001 angstrom",
        clustering="average",
        output_selection="all",
        interpolation_scope="component",
    )
    samples.save(out / "elastic.zip")
    saved = enm.SampledConformations.load(out / "elastic.zip")
    if saved.parents.tolist() != [-1] + [0] * 12 or saved.atom_indices.tolist() != list(
        range(len(mapping["keys"]))
    ):
        raise ValueError("Check duplicate proposals, lineage and atom order")
    x = _coordinates(saved.molecular_system)
    np.testing.assert_allclose(x[0], _coordinates(src)[0], atol=1e-9)
    ca, heavy = mapping["ca"], mapping["heavy"]
    a, b = mapping["edges"].T
    lengths = np.linalg.norm(x[:, a] - x[:, b], axis=-1)
    changes = abs(lengths - lengths[0]).max(axis=1)
    rms = np.sqrt(np.mean(np.sum((x[:, ca] - x[0, ca]) ** 2, axis=2), axis=1))
    np.testing.assert_allclose(rms[1:], amplitude_A / 10, atol=1e-6)
    original = cKDTree(x[0, heavy]).query_pairs(0.1)
    rows = []
    for i, coords in enumerate(x):
        new = cKDTree(coords[heavy]).query_pairs(0.1) - original
        valid = bool(changes[i] <= 0.03 and not new)
        rows.append(
            dict(
                index=i,
                coefficients=([None] + coefficients)[i],
                rms_nm=float(rms[i]),
                max_bond_delta_nm=float(changes[i]),
                new_close_pairs=len(new),
                accepted=valid,
            )
        )
        if witnesses:
            j = int(np.argmax(abs(lengths[i] - lengths[0])))
            rows[-1].update(
                pair_indices=[[int(heavy[u]), int(heavy[v])] for u, v in sorted(new)],
                bond_indices=[int(a[j]), int(b[j])],
                lengths_nm=[float(lengths[0, j]), float(lengths[i, j])],
            )
    return x, rows


def _trajectory(path, mapping, reference, out):
    import molsysmt as msm

    from pharmacophoremt import pyunitwizard as puw

    src = msm.convert(str(path), to_form="molsysmt.Structures")
    time = puw.get_value(msm.get(src, time=True), to_unit="ps")
    steps = np.array(msm.get(src, structure_id=True), dtype=int)
    np.testing.assert_allclose(time, np.arange(10001) * 10, rtol=0, atol=0.001)
    np.testing.assert_array_equal(steps, np.arange(10001) * 5000)
    xyz = _coordinates(src)
    if xyz.shape != (10001, 1665, 3):
        raise ValueError("Unexpected trajectory axes")
    pieces = [_project(x, reference, mapping) for x in np.array_split(xyz[1:], 100)]
    trace = {key: np.concatenate([piece[key] for piece in pieces]) for key in pieces[0]}
    trace.update(time_ps=time[1:], step=steps[1:])
    np.savez_compressed(out.with_suffix(".npz"), **trace)
    _native(xyz[1], mapping, 1, out.with_suffix(".json"))
    return float(np.abs(xyz[0] - reference).max())


def _run(inputs, out, atlas):
    import gemmi

    if _sha(inputs / "2ppp_A.zip") != _ATLAS:
        raise ValueError("Different ATLAS archive")
    if (
        _sha(inputs / "2PPP.cif")
        != "ecfc81001502837f47ff2346fb4690d55c54b79899e533931755964abb3f5309"
    ):
        raise ValueError("Review the original crystal revision")
    crystal = gemmi.read_structure(str(inputs / "2PPP.cif"))
    if any(r.name != "HOH" and r.het_flag != "A" for r in crystal[0]["A"]):
        raise ValueError("Review original ligand history")
    with ZipFile(inputs / "2ppp_A.zip") as z:
        for name in ["2ppp_A.pdb"] + [f"2ppp_A_prod_R{i}_fit.xtc" for i in range(1, 4)]:
            z.extract(name, atlas)
    src, mapping = _source(atlas)
    x, rows = _elastic(src, mapping, out)
    print("Static and elastic", len(rows), sum(r["accepted"] for r in rows), flush=True)
    meta = {key: np.asarray(value).tolist() for key, value in mapping.items()}
    (out / "mapping.json").write_text(json.dumps(meta))
    (out / "lineage.json").write_text(json.dumps(rows, indent=2))
    np.savez_compressed(out / "ensemble.npz", **_project(x, x[0], mapping))
    for i, coords in enumerate(x):
        if rows[i]["accepted"]:
            _native(coords, mapping, i, out / f"model-{i:02d}.json")
    first = []
    for i in range(1, 4):
        path = atlas / f"2ppp_A_prod_R{i}_fit.xtc"
        delta = _trajectory(path, mapping, x[0], out / f"R{i}")
        first.append(dict(replica=i, sha256=_sha(path), initial_max_delta_nm=delta))
        print("Verified", i, delta, flush=True)
    return first


def main():
    import ackredit
    import elastnetmt as enm

    import pharmacophoremt as phmt
    from pharmacophoremt import pyunitwizard as puw

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--unit", choices=["nm", "angstrom"], required=True)
    args = parser.parse_args()
    args.output.mkdir()
    with (
        TemporaryDirectory() as folder,
        puw.context(
            standard_units=[
                args.unit,
                "ps",
                "radians",
                "K",
                "kJ/mol",
                "kJ/mol/nm",
                "1/ps",
            ]
        ),
        ackredit.session("2PPP geometry"),
        ackredit.capture("Receptor models") as report,
        phmt.attribution(),
        enm.attribution(),
    ):
        first = _run(args.inputs, args.output, Path(folder))
    (args.output / "run.json").write_text(
        json.dumps(
            dict(
                trajectories=first, attribution=json.loads(report.attribution.to_json())
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
