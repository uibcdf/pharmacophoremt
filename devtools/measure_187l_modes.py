"""Measure fixed and moving 187L probes on the whole protein and signed ANM paths.

Case-specific replay of the 2026-12-27 native archive. See
devguide/dynamics_and_msm.md for the pinned providers and evidence contract.
"""

import argparse
import csv
import json
from pathlib import Path

import ackredit
import bindingmt as bmt
import molsysmt as msm
import numpy as np

import pharmacophoremt as phmt
from devtools import compare_187l_receptors as pilot
from devtools.compare_receptor_geometry import (
    _KEYS,
    _SITE,
    _distances,
    _geometry,
    _model,
    _site,
)
from devtools.receive_181l_site_pilot import _json, _nm, _require, _sha256
from pharmacophoremt import pyunitwizard as puw

_ARCHIVE = "fb209c49ade5956d779a42d2213288078487aa036279276a53e24ddc18cdc13e"
_MAPPING = "31eb10479d19810419fcdf0abaa32eb147b48f1d2bf3e138d8702c4c64d52894"
_TOL = 1e-12  # nm, ambiguity and tie guard of the original point control
_RADIUS = 0.12
_POSITIVE = 0.05
_STEPS = np.arange(-2, 3) * 0.02  # signed nodal RMS in nm
_MODES = (0, 2, 5)


def _verify(root, expected):
    manifest = root / "SHA256SUMS"
    _require(_sha256(manifest) == expected, "Unexpected 187L manifest")
    for line in manifest.read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        _require(_sha256(root / name) == digest, f"Different 187L input {name}")


def _masks(atoms, site, donors):
    """Split a distance axis by original atom index, retaining provider order."""
    all_ids, local = set(atoms), set(site)
    _require(
        atoms.ndim == 1
        and np.issubdtype(atoms.dtype, np.integer)
        and np.all(atoms >= 0)
        and len(all_ids) == len(atoms)
        and len(local) == len(site)
        and 0 < len(set(donors)) == len(donors)
        and set(donors) <= local < all_ids,
        "Invalid heavy atom partition",
    )
    inside = np.isin(atoms, site)
    return {"site": inside, "outside": ~inside, "whole": np.ones(len(atoms), bool)}


def _nearest(distances, atoms, masks):
    _require(
        distances.shape == atoms.shape
        and np.isfinite(distances).all()
        and np.all(distances >= 0),
        "Invalid probe distances",
    )
    result = {}
    for group, mask in masks.items():
        minimum = float(distances[mask].min())
        gap = minimum - _RADIUS
        _require(abs(gap) > _TOL, "Ambiguous exclusion boundary")
        tied = sorted(atoms[mask & (abs(distances - minimum) <= _TOL)].tolist())
        result[group] = (tied, minimum, gap)
    _require(
        result["whole"][1] == min(result["site"][1], result["outside"][1]),
        "Inconsistent whole-protein minimum",
    )
    return result


def _sphere_relation(clearance):
    """Bound one whole positive sphere using the closest equal-radius exclusion."""
    _require(abs(abs(clearance) - _POSITIVE) > _TOL, "Ambiguous sphere boundary")
    if clearance < -_POSITIVE:
        return "inside_one"
    if clearance > _POSITIVE:
        return "outside_all"
    return "intersects"  # No conclusion about coverage by the union.


def _probe_rows(system, index, atoms, labels, heavy, pairs, reference, centers):
    """Measure all ten positions against the identical aligned heavy atoms."""
    masks = _masks(atoms, heavy, [n for n, _ in pairs])
    probes = np.vstack([reference, centers])
    distances = _nm(
        msm.structure.get_distances(
            puw.quantity(probes[None], "nm"),
            molecular_system_2=system,
            structure_indices_2=[index],
            selection_2=atoms.tolist(),
            pbc=False,
            parallel=False,
            num_threads=1,
            use_gpu=False,
        )
    )[0]
    # Independently verify the two-system axes before resolving atom identities.
    xyz = pilot._xyz(system)[index]
    np.testing.assert_allclose(
        distances,
        np.linalg.norm(probes[:, None] - xyz[atoms], axis=-1),
        rtol=0,
        atol=_TOL,
    )
    shift, local = pilot._support(reference, centers, xyz[heavy])
    rows = []
    for i, ((resid, name), (n, h)) in enumerate(zip(_SITE.items(), pairs, strict=True)):
        row = dict(
            probe=name + resid,
            donor=n,
            hydrogen=h,
            shift_nm=f"{shift[i]:.9f}",
            within_sphere=int(shift[i] < _POSITIVE),
        )
        for kind, values in (
            ("fixed", distances[i]),
            ("moving", distances[i + len(pairs)]),
        ):
            nearest = _nearest(values, atoms, masks)
            if kind == "moving":
                row["moving_sphere"] = _sphere_relation(nearest["whole"][2])
            for group, (indices, minimum, gap) in nearest.items():
                prefix = f"{kind}_{group}"
                row[prefix + "_indices"] = "|".join(map(str, indices))
                row[prefix + "_atoms"] = "|".join(labels[j] for j in indices)
                row[prefix + "_distance_nm"] = f"{minimum:.9f}"
                row[prefix + "_clearance_nm"] = f"{gap:.9f}"
            for group in ("site", "whole"):
                row[f"{kind}_{group}_clear"] = int(nearest[group][2] > 0)
        for group in ("site", "whole"):
            row[f"fixed_{group}_supported"] = (
                row["within_sphere"] * row[f"fixed_{group}_clear"]
            )
        _require(row["fixed_site_supported"] == local[i], "Changed local decision")
        rows.append(row)
    return rows


def _walk(network, source, mode, output):
    import elastnetmt as enm

    result = enm.traverse_modes(
        network,
        [mode],
        amplitude="0.40 angstrom",
        steps_per_direction=2,
        direction="both",
        max_structures=5,
        output_selection="all",
        reconstruction="lindelint",
        interpolation_scope="component",
    )
    path = output / f"mode-{mode}.zip"
    result.save(path)
    saved = enm.ModeSamples.load(path)
    nodes = np.asarray(msm.select(source, selection='atom_name=="CA"'))
    _require(
        saved.atom_indices.tolist() == pilot._ATOMS
        and saved.mode_indices.tolist() == [mode]
        and len(nodes) == 164
        and np.array_equal(saved.node_atom_indices, nodes)
        and saved.parameters["source_structure_index"] == 0
        and saved.parameters["interpolation_scope"] == "component",
        "Unexpected elastic path or atom mapping",
    )
    for values in (saved.coefficients, saved.realized_coefficients):
        np.testing.assert_allclose(_nm(values), _STEPS[:, None], rtol=0, atol=_TOL)
    np.testing.assert_allclose(_nm(saved.nodal_rms), abs(_STEPS), atol=_TOL, rtol=0)
    np.testing.assert_allclose(_nm(saved.off_subspace_rms), 0, atol=_TOL)
    xyz = pilot._xyz(saved.molecular_system)
    np.testing.assert_allclose(
        xyz, pilot._xyz(result.molecular_system), atol=_TOL, rtol=0
    )
    np.testing.assert_allclose(xyz[2], pilot._xyz(source)[0], atol=_TOL, rtol=0)
    np.testing.assert_allclose(
        xyz[:, nodes] - xyz[2, nodes],
        _STEPS[:, None, None] * saved.mode_directions[0],
        rtol=0,
        atol=_TOL,
    )
    return saved


def _check_overlap(paths, previous):
    """Compare the signed basis to the two archived fixed mixtures at the root."""
    nodes = previous.node_atom_indices
    basis = np.stack([path.mode_directions[0] for path in paths])
    flat = basis.reshape(len(paths), -1)
    np.testing.assert_allclose(flat @ flat.T / len(nodes), np.eye(3), atol=_TOL, rtol=0)
    signs = np.sign(flat[np.arange(3), np.argmax(abs(flat), axis=1)])
    coefficients = np.asarray(previous.parameters["relative_coefficients"]) * signs
    coefficients /= np.linalg.norm(coefficients, axis=1, keepdims=True)
    xyz = pilot._xyz(previous.molecular_system)
    delta = xyz[1:, nodes] - xyz[0, nodes]
    observed = delta.reshape(2, -1) @ flat.T / (len(nodes) * 0.04)
    np.testing.assert_allclose(observed, coefficients, rtol=0, atol=1e-10)
    np.testing.assert_allclose(
        delta.reshape(2, -1), 0.04 * coefficients @ flat, rtol=0, atol=_TOL
    )
    repeat = 4 if observed[0, 0] > 0 else 0
    np.testing.assert_allclose(
        pilot._xyz(paths[0].molecular_system)[repeat], xyz[1], atol=_TOL, rtol=0
    )
    return dict(
        mode_indices=list(_MODES),
        projections=observed.tolist(),
        anm_1_repeat=f"mode-0-{repeat}",
    )


def _aligned(system, source, anchors, bonds):
    raw = pilot._xyz(system)
    box = msm.get(system, box=True)
    lengths = pilot._check_bonds(raw, bonds, None if box is None else _nm(box))
    aligned, fits = pilot._align(system, source, anchors)
    pilot._check_topology(source, aligned)
    _require(
        _site(aligned) == _site(source)
        and list(msm.get(aligned, structure_chemical_state_index=True))
        == [0] * len(raw),
        "Different aligned site or chemical state",
    )
    return aligned, fits, lengths


def _inspect(source, previous, original, output, paths):
    named, pairs = _site(source)
    heavy = sorted(named)
    anchors = [j for j, key in zip(named, _KEYS, strict=True) if key[2] in pilot._FIT]
    ids, groups, names, elements = msm.get(
        source,
        element="atom",
        group_id=True,
        group_name=True,
        atom_name=True,
        atom_type=True,
    )
    labels = [f"{g}{i}-{n}" for i, g, n in zip(ids, groups, names, strict=True)]
    atoms = np.asarray(msm.select(source, selection='atom_type!="H"'))
    _require(
        len(atoms) == 1306
        and np.array_equal(atoms, np.flatnonzero(np.asarray(elements) != "H")),
        "Different protein heavy atoms",
    )
    bonds = np.asarray(msm.get(source, element="bond", bonded_atom_pairs=True))
    _require(bonds.shape == (2657, 2), "Different protein connectivity")
    site = bmt.BindingSite.from_dict(_json(original / "site.json"), experimental=True)
    with (original / "comparison.csv").open() as stream:
        old_rows = {row["member"]: row for row in csv.DictReader(stream)}
    branches = [
        ("md", source, [0, 1, 2]),
        ("anm", previous.molecular_system, [0, 0, 0]),
    ]
    branches.extend(
        (f"mode-{mode}", path.molecular_system, [0] * 5)
        for mode, path in zip(_MODES, paths, strict=True)
    )
    results, scan = [], []
    for branch, system, axis in branches:
        aligned, fits, lengths = _aligned(system, source, anchors, bonds)
        walked = branch.startswith("mode-")
        for index, transform in enumerate(fits):
            if (branch == "anm" and index == 0) or (walked and index == 2):
                continue
            key = "static-0" if branch == "md" and index == 0 else f"{branch}-{index}"
            targets, local_xyz = _geometry(aligned, index, heavy, pairs)
            if walked:
                region = pilot._region(site, source, aligned, axis, index, heavy)
                (output / f"{key}-region.json").write_text(
                    json.dumps(region, allow_nan=False) + "\n"
                )
                query = _model(aligned, index, heavy, pairs, True, targets)
                query.metadata["comparison"] = dict(
                    member=key,
                    source_sha256=pilot._PROTEIN,
                    mapping_sha256=pilot._MAP,
                    source_structure_index=0,
                    anchors=anchors,
                    transform=transform,
                    heavy=heavy,
                    donor_pairs=pairs,
                    path=branch + ".zip",
                    coefficient_nm=float(_STEPS[index]),
                )
                phmt.io.to_json(query, output / f"{key}.json")
            model = phmt.io.load_json((output if walked else original) / f"{key}.json")
            record = model.metadata["comparison"]
            _require(
                model.ref_struct == index
                and record["member"] == key
                and record["source_sha256"] == pilot._PROTEIN
                and record["mapping_sha256"] == pilot._MAP
                and record["source_structure_index"] == axis[index]
                and record["heavy"] == heavy
                and record["donor_pairs"] == pairs
                and record["anchors"] == anchors,
                "Mismatched archived query",
            )
            if walked:
                _require(
                    record == query.metadata["comparison"], "Changed path identity"
                )
            _distances(model, targets, local_xyz)
            _require(
                all(s.essential for s in model.interaction_sites[:5]),
                "Expected five required acceptor spheres",
            )
            centers = np.stack([_nm(s.center) for s in model.interaction_sites[:5]])
            if key == "static-0":
                reference = centers
            rows = _probe_rows(
                aligned, index, atoms, labels, heavy, pairs, reference, centers
            )
            if not walked:
                old = old_rows[key]
                _require(
                    [row["shift_nm"] for row in rows]
                    == [old[r["probe"] + "_shift_nm"] for r in rows]
                    and sum(r["fixed_site_supported"] for r in rows)
                    == int(old["supported"])
                    and sum(1 - r["moving_site_clear"] for r in rows)
                    == int(old["blocked_centers"]),
                    "Local replay differs from the original five models",
                )
            for row in rows:
                identity = dict(member=key, structure_index=index)
                if walked:
                    identity.update(
                        mode=int(branch.split("-")[1]),
                        coefficient_nm=f"{_STEPS[index]:.2f}",
                        fit_rmsd_nm=f"{transform['rmsd']:.9f}",
                        longest_bond_nm=f"{lengths[index].max():.9f}",
                    )
                (scan if walked else results).append(identity | row)
    _require(len(results) == 25 and len(scan) == 60, "Incomplete comparison")
    return results, scan


def _run(folder, archive, output, unit):
    import elastnetmt as enm

    _verify(folder, _MAPPING)
    _verify(archive, _ARCHIVE)
    original = archive / unit
    output.mkdir()
    with (
        ackredit.session("187L signed modes and whole-protein clearance"),
        ackredit.capture("187L") as credits,
        enm.attribution(),
        phmt.attribution(),
    ):
        source = pilot._receive(folder)
        before = pilot._xyz(source).copy()
        previous = enm.SampledConformations.load(original / "elastic.zip")
        _require(
            previous.atom_indices.tolist() == pilot._ATOMS
            and previous.parameters["mode_indices"] == list(_MODES)
            and previous.parents.tolist() == [-1, 0, 0]
            and np.array_equal(
                previous.node_atom_indices,
                msm.select(source, selection='atom_name=="CA"'),
            ),
            "Different archived elastic mapping",
        )
        np.testing.assert_allclose(
            pilot._xyz(previous.molecular_system)[0], before[0], atol=_TOL, rtol=0
        )
        network = enm.AnisotropicNetworkModel(
            source,
            selection='atom_name=="CA"',
            structure_index=0,
            cutoff="12 angstrom",
            pbc=False,
        )
        paths = [_walk(network, source, mode, output) for mode in _MODES]
        values = network.get_eigenvalues()
        _require(
            len(values) >= 7 and values[0] > 0 and np.all(np.diff(values[:7]) > 1e-8),
            "Check the 187L eigenspace before comparing individual modes",
        )
        overlap = _check_overlap(paths, previous)
        overlap["first_seven_positive_eigenvalues"] = values[:7].tolist()
        rows, scan = _inspect(source, previous, original, output, paths)
        np.testing.assert_array_equal(before, pilot._xyz(source))

    for name, records in [("clearance", rows), ("modes", scan)]:
        with (output / f"{name}.csv").open("x", newline="") as stream:
            writer = csv.DictWriter(
                stream, fieldnames=list(records[0]), lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(records)
    (output / "overlap.json").write_text(
        json.dumps(overlap, indent=2, allow_nan=False) + "\n"
    )
    (output / "attribution.json").write_text(credits.attribution.to_json() + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="MolSysMT #799 protein and map")
    parser.add_argument("archive", type=Path, help="Original PHMT 187L run directory")
    parser.add_argument("output", type=Path, help="New directory for this run")
    parser.add_argument("--unit", choices=["nm", "angstrom"], default="nm")
    args = parser.parse_args()
    with puw.context(
        standard_units=[args.unit, "ps", "radians", "K", "kJ/mol", "kJ/mol/nm", "1/ps"]
    ):
        _run(args.folder, args.archive, args.output, args.unit)


if __name__ == "__main__":
    main()
