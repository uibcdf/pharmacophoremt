"""Mapped X-H observations for the registered FKBP transfer comparison.

Use the two original ATLAS archives and the wwPDB crystals. No observation
constitutes a producer-certified XTC map or a chemical assignment.
"""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np

from devtools.fkbp12_ensemble import (
    _ATLAS,
    _PAIRS,
    _SITE,
    _coordinates,
    _elastic,
    _fit,
    _native,
    _project,
    _sha,
    _source,
)

_INPUTS = {
    "2ppp_A": (
        _ATLAS,
        "ecfc81001502837f47ff2346fb4690d55c54b79899e533931755964abb3f5309",
    ),
    "3kz7_A": (
        "0d581300b4cf15e1e5a8eee35653f2296ab9f845261307d93334cf85c3bd6711",
        "22c22591128af75d6c8dba88059499239224ed96c8cba8a43324c1d4f5866741",
    ),
}
_SECOND = (30, 57, 66, 67, 70, 93, 111)


def _crystals(dirs):
    import gemmi
    from Bio import Align
    from Bio.Align import substitution_matrices

    sequences = []
    for entry, folder in zip(_INPUTS, dirs, strict=True):
        pdb = folder / (entry[:4].upper() + ".cif")
        if (_sha(folder / (entry + ".zip")), _sha(pdb)) != _INPUTS[entry]:
            raise ValueError("Input revision differs from registration")
        c = gemmi.read_structure(str(pdb))[0]["A"]
        amino = [r for r in c if r.het_flag == "A"]
        if [r.seqid.num for r in amino] != list(
            range(1, 108) if entry == "2ppp_A" else range(106, 225)
        ):
            raise ValueError("Unmapped sequence positions")
        sequences.append(
            "".join(gemmi.find_tabulated_residue(r.name).one_letter_code for r in amino)
        )
    aligner = Align.PairwiseAligner(
        substitution_matrix=substitution_matrices.load("BLOSUM62"),
        open_gap_score=-10,
        extend_gap_score=-0.5,
    )
    (alignment,) = aligner.align(*sequences)
    mapping = {i + 1: j + 1 for i, j in alignment.indices.T if min(i, j) >= 0}
    if tuple(mapping[k] for k in _SITE) != _SECOND:
        raise ValueError("Review homologous anchors")
    return sequences


def _check_names(keys, compiled):
    renamed = []
    for i, ((r, res, a), (s, other, b)) in enumerate(zip(keys, compiled, strict=True)):
        if (r, res) != (s, other):
            raise ValueError("Residue mapping mismatch")
        if a != b:
            if a[0] not in "123" or not a[1:].startswith("H") or a[1:] + a[0] != b:
                raise ValueError("Atom mapping mismatch")
            renamed.append(i)
    return renamed


def _tpr(path, src, ordered, mapping):
    import MDAnalysis as md
    import molsysmt as msm

    n = int(msm.get(str(path), n_atoms=True))
    names = bool(msm.has_attribute(str(path), "atom_name"))
    u = md.Universe(str(path))
    p = u.select_atoms("protein")
    count = len(ordered)
    if n != len(u.atoms) or len(p) != count:
        raise ValueError("TPR count mismatch")
    np.testing.assert_array_equal(p.indices, np.arange(count))
    np.testing.assert_array_equal(np.flatnonzero(p.masses > 2), mapping["heavy"])
    renamed = _check_names(ordered, zip(p.resids, p.resnames, p.names, strict=True))
    edges = np.array(u.bonds.indices)
    if np.any((edges[:, 0] < count) ^ (edges[:, 1] < count)):
        raise ValueError("Unexpected boundary bond")
    a = {tuple(sorted(pair)) for pair in edges if max(pair) < count}
    b = {
        tuple(sorted(pair))
        for pair in msm.get(src, element="bond", bonded_atom_pairs=True)
    }
    if a != b:
        raise ValueError(f"Protein edges differ by {len(a ^ b)}")
    return dict(
        sha256=_sha(path),
        particles=n,
        msm_native_names=names,
        protein_atoms=count,
        renamed_h=len(renamed),
        bonds=len(a),
        protein_charge_e=round(float(p.charges.sum()), 5),
        mapping_status="prefix consistent, producer subset unverified",
    )


def _vectors(x, reference, mapping):
    x = np.asarray(x, float)
    result = _project(x, reference, mapping)
    a, h = mapping["pairs"].T
    bonds = x[:, h] - x[:, a]
    unit = bonds / np.linalg.norm(bonds, axis=2, keepdims=True)
    result["directions"] = unit @ result["rotation"]
    ca = mapping["ca"]
    rotation, _, _ = _fit(x[:, ca], reference[ca])
    result["whole_directions"] = unit @ rotation
    return result


def _trajectory(path, ref, mapping, out):
    import mdtraj
    import molsysmt as msm

    from pharmacophoremt import pyunitwizard as puw

    system = msm.convert(str(path), to_form="molsysmt.Structures")
    ps = puw.get_value(msm.get(system, time=True), to_unit="ps")
    steps = np.array(msm.get(system, structure_id=True), dtype=np.int64)
    np.testing.assert_array_equal(ps, np.arange(10001) * 10)
    np.testing.assert_array_equal(steps, np.arange(10001) * 5000)
    xyz = _coordinates(system)
    if xyz.shape != (10001, len(ref), 3):
        raise ValueError("Unexpected XTC shape")
    with mdtraj.formats.XTCTrajectoryFile(str(path)) as reader:
        for i in (0, 1, 5000, 10000):
            reader.seek(i)
            x, t, step, _ = reader.read(1)
            np.testing.assert_allclose(xyz[i], x[0], atol=1e-6, rtol=0)
            if t[0] != ps[i] or step[0] != steps[i]:
                raise ValueError("Independent timing mismatch")
    err = float(np.abs(xyz[0] - ref).max())
    if err > 1e-4:
        raise ValueError("Initial position mismatch")
    pieces = [_vectors(x, ref, mapping) for x in np.array_split(xyz[1:], 100)]
    trace = {k: np.concatenate([t[k] for t in pieces]) for k in pieces[0]}
    np.savez_compressed(out, **trace, ps=ps[1:], step=steps[1:])
    return dict(sha256=_sha(path), initial_max_delta_nm=err, verified_samples=4)


def _run(folder, entry, sequence, out):
    import gemmi

    archive = folder / f"{entry}.pdb"
    chain = gemmi.read_structure(str(archive))[0][0]
    actual = "".join(
        gemmi.find_tabulated_residue(r.name).one_letter_code.upper() for r in chain
    )
    # Account for CHARMM histidine names in GROMACS output.
    actual = "".join(
        "H" if r.name in {"HSE", "HSD", "HSP"} else a
        for r, a in zip(chain, actual, strict=True)
    )
    if actual != sequence:
        raise ValueError(
            f"Sequence changed at {[(i, a, b) for i, (a, b) in enumerate(zip(actual, sequence)) if a != b]}"
        )
    ordered = [(r.seqid.num, r.name, a.name) for r in chain for a in r]
    site = _SITE if entry == "2ppp_A" else _SECOND
    donors = [(site[_SITE.index(r)], *spec) for r, *spec in _PAIRS]
    src, mapping = _source(folder, entry=entry, site=site, donors=donors)
    ref = _coordinates(src)[0]
    np.testing.assert_allclose(
        ref,
        np.array([a.pos.tolist() for r in chain for a in r]) / 10,
        rtol=0,
        atol=1e-6,
    )
    rows = []
    for i in range(1, 4):
        tpr = folder / f"{entry}_prod_R{i}.tpr"
        rows.append(dict(tpr=_tpr(tpr, src, ordered, mapping)))
    print(entry, rows[0]["tpr"], flush=True)
    out.mkdir()
    (out / "mapping.json").write_text(
        json.dumps({k: np.asarray(v).tolist() for k, v in mapping.items()})
    )
    for i, row in enumerate(rows, 1):
        xtc = folder / f"{entry}_prod_R{i}_fit.xtc"
        row["xtc"] = _trajectory(xtc, ref, mapping, out / f"R{i}.npz")
        print(entry, i, row["xtc"]["initial_max_delta_nm"], flush=True)
    np.savez_compressed(out / "reference.npz", **_vectors(ref[None], ref, mapping))
    _native(ref, mapping, 0, out / "reference.json", entry=entry[:4].upper())
    for k in (1, 2, 4):
        group = out / f"elastic{k}"
        group.mkdir()
        coords, history = _elastic(
            src, mapping, group, amplitude_A=k / 10, witnesses=True
        )
        with np.load(group / "elastic.zip") as z:
            params = json.loads(z["metadata"].item())["parameters"]
        for i, proposal in enumerate(params["proposals"]):
            if (
                proposal["structure_index"] != i + 1
                or proposal["draw_index"] != i
                or proposal["status"] != "retained"
            ):
                raise ValueError("Inspect compressed proposal order")
            np.testing.assert_array_equal(
                history[i + 1]["coefficients"], params["relative_coefficients"][i]
            )
        (group / "history.json").write_text(json.dumps(history))
        np.savez_compressed(group / "proposals.npz", **_vectors(coords, ref, mapping))
        print(entry, k, "done", flush=True)
    return dict(site=list(site), donors=donors, heavy=len(mapping["heavy"]), rows=rows)


def main():
    import ackredit
    import elastnetmt as enm

    import pharmacophoremt as phmt
    from pharmacophoremt import pyunitwizard as puw

    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("fkbp12", "fkbp25", "out"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--unit", choices=["nm", "angstrom"], required=True)
    args = parser.parse_args()
    args.out.mkdir()
    folders = [args.fkbp12, args.fkbp25]
    sequences = _crystals(folders)
    with (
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
        ackredit.session("FKBP transfer"),
        ackredit.capture("Molecular observations") as credits,
        phmt.attribution(),
        enm.attribution(),
    ):
        results = {}
        for entry, inputs, seq in zip(_INPUTS, folders, sequences, strict=True):
            with TemporaryDirectory() as tmp, ZipFile(inputs / f"{entry}.zip") as z:
                for name in [entry + ".pdb"] + [
                    f"{entry}_prod_R{i}{ext}"
                    for i in (1, 2, 3)
                    for ext in (".tpr", "_fit.xtc")
                ]:
                    z.extract(name, tmp)
                results[entry] = _run(Path(tmp), entry, seq, args.out / entry)
        (args.out / "topology.json").write_text(
            json.dumps(results, sort_keys=True, indent=2) + "\n"
        )
    (args.out / "attribution.json").write_text(credits.attribution.to_json())


if __name__ == "__main__":
    main()
