"""Compare a shared 187L receptor with elastic proposals and mapped MD structures.

See devguide/dynamics_and_msm.md. This case uses optional sibling providers
and the original MolSysMT #799 protein and trajectory map.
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
from devtools.compare_receptor_geometry import (
    _GROMACS,
    _KEYS,
    _SITE,
    _changes,
    _distances,
    _geometry,
    _model,
    _site,
)
from devtools.receive_181l_site_pilot import _json, _nm, _require, _sha256
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.io import load_json, to_json

_MAP = "ee3705f9beb0703b452f793ed733d52d461dd2a327f6ddb3512d0f70e90c40e2"
_PROTEIN = "cd22b0486bcb515d253315b88e993e8f5b411220d2cced2215a877373dd31875"
_PILOT = (
    Path(__file__).resolve().parents[1]
    / "devguide/evidence/flexible_receptors_20261227.csv"
)
_ATOMS = list(range(2637))
_FIT = ("N", "CA", "C")


def _xyz(system):
    return _nm(msm.get(system, element="atom", coordinates=True))


def _check_axis(mapping):
    _require(
        mapping["protein_sha256"] == _PROTEIN
        and mapping["protein_to_carrier_atom_indices"] == _ATOMS
        and mapping["protein_to_trajectory_atom_indices"] == _ATOMS
        and mapping["structure_id"] == ["0", "10", "20"]
        and mapping["time_ps"] == [0, 0.01, 0.02]
        and mapping["chemical_state_index"] == [0, 0, 0],
        "Different 187L atom or structure mapping",
    )


def _receive(folder):
    path = folder / "protein.h5msm"
    _require(
        _sha256(path) == _PROTEIN and _sha256(folder / "mapping.json") == _MAP,
        "Different MolSysMT #799 input",
    )
    mapping = _json(folder / "mapping.json")
    _check_axis(mapping)
    source = msm.h5msm.read(path)
    demo = msm.systems["187L GROMACS"]
    for name, digest in _GROMACS.items():
        _require(
            _sha256(Path(demo[name])) == mapping["files"][name]["sha256"] == digest,
            "Different MD input",
        )
    trajectory = msm.convert(
        demo["187l.trr"],
        to_form="molsysmt.Structures",
        selection=mapping["protein_to_trajectory_atom_indices"],
    )
    for system in (source, trajectory):
        _require(
            list(msm.get(system, structure_id=True)) == mapping["structure_id"],
            "MD steps changed",
        )
        np.testing.assert_allclose(
            puw.get_value(msm.get(system, time=True), to_unit="ps"),
            mapping["time_ps"],
            rtol=0,
            atol=1e-10,
        )
    np.testing.assert_allclose(_xyz(source), _xyz(trajectory), atol=1e-12, rtol=0)
    np.testing.assert_allclose(
        _nm(msm.get(source, box=True)),
        _nm(msm.get(trajectory, box=True)),
        rtol=0,
        atol=1e-12,
    )
    return source


def _check_bonds(xyz, bonds, box):
    delta = xyz[:, bonds[:, 0]] - xyz[:, bonds[:, 1]]
    lengths = np.linalg.norm(delta, axis=-1)
    _require(
        np.isfinite(xyz).all() and np.all(lengths > 0), "Invalid receptor geometry"
    )
    if box is not None:
        fractional = delta @ np.linalg.inv(box)
        _require(np.all(abs(fractional) < 0.5), "Split protein across periodic images")
    return lengths


def _sample(source, output):
    import elastnetmt as enm

    network = enm.AnisotropicNetworkModel(
        source,
        selection='atom_name=="CA"',
        structure_index=0,
        cutoff="12 angstrom",
        pbc=False,
    )
    samples = enm.sample_conformations(
        network,
        mode_indices=[0, 2, 5],
        relative_coefficients=[[1, 0, 0], [0, 1, -0.4]],
        generations=1,
        max_parents=2,
        amplitude="0.40 angstrom",
        cluster_radius="0.001 angstrom",
        clustering="average",
        output_selection="all",
        interpolation_scope="component",
    )
    path = output / "elastic.zip"
    samples.save(path)
    reopened = enm.SampledConformations.load(path)
    _require(
        reopened.parents.tolist() == [-1, 0, 0]
        and reopened.generations.tolist() == [0, 1, 1]
        and reopened.atom_indices.tolist() == _ATOMS
        and reopened.parameters["source_structure_index"] == 0
        and reopened.parameters["mode_indices"] == [0, 2, 5]
        and reopened.parameters["relative_coefficients"] == [[1, 0, 0], [0, 1, -0.4]]
        and reopened.parameters["proposals_per_generation"] == [2],
        "Different elastic sampling or atom mapping",
    )
    nodes = reopened.node_atom_indices
    _require(
        len(nodes) == 164
        and np.array_equal(nodes, msm.select(source, selection='atom_name=="CA"')),
        "Unexpected ANM nodes",
    )
    xyz = _xyz(reopened.molecular_system)
    np.testing.assert_allclose(xyz, _xyz(samples.molecular_system), rtol=0, atol=1e-12)
    np.testing.assert_allclose(xyz[0], _xyz(source)[0], rtol=0, atol=1e-12)
    rms = np.sqrt(
        np.mean(np.sum((xyz[:, nodes] - xyz[0, nodes]) ** 2, axis=-1), axis=1)
    )
    np.testing.assert_allclose(rms, [0, 0.04, 0.04], rtol=0, atol=1e-10)
    return reopened.molecular_system


def _check_fit(raw, fitted, reference, anchors, transforms):
    _require(
        [t["structure_index"] for t in transforms] == list(range(len(raw))),
        "Different structure axis in fit",
    )
    for xyz, observed, t in zip(raw, fitted, transforms, strict=True):
        rotation = np.asarray(t["rotation"])
        center = np.asarray(t["rotation_center"])
        _require(
            t["length_unit"] == "nm"
            and t["reference_structure_index"] == 0
            and np.linalg.det(rotation) > 0,
            "Invalid fit transform",
        )
        np.testing.assert_allclose(rotation @ rotation.T, np.eye(3), rtol=0, atol=1e-10)
        predicted = (xyz - center) @ rotation.T + center + t["translation"]
        np.testing.assert_allclose(observed, predicted, rtol=0, atol=1e-11)
        rmsd = np.sqrt(
            np.mean(np.sum((observed[anchors] - reference[anchors]) ** 2, axis=1))
        )
        np.testing.assert_allclose(rmsd, t["rmsd"], rtol=0, atol=1e-11)


def _align(system, source, anchors):
    raw = _xyz(system)
    fit = msm.structure.least_rmsd_fit(
        system,
        selection_fit=anchors,
        reference_molecular_system=source,
        reference_selection_fit=anchors,
        reference_structure_index=0,
        precision="double",
        use_gpu=False,
        return_report=True,
    )
    report = fit["report"]
    _require(report["status"] == "ok", "Rejected receptor alignment")
    aligned = fit["molecular_system"]
    _check_fit(raw, _xyz(aligned), _xyz(source)[0], anchors, report["transforms"])
    return aligned, report["transforms"]


def _region(site, source, aligned, axis, index, heavy):
    # Both the fitted trajectory and the sampled output have a checked identity map.
    atom_map = dict(
        schema="molsysmt.atom_map@1",
        n_source_atoms=len(_ATOMS),
        n_output_atoms=len(_ATOMS),
        source_to_output_atom_indices=_ATOMS,
        output_to_source_atom_indices=_ATOMS,
    )
    region = site.resolve_region(
        source,
        target=aligned,
        atom_map=atom_map,
        structure_correspondence=axis,
        structure_index=axis[index],
        target_structure_index=index,
        chemical_state=0,
        expansion="listed_atoms",
    )
    projection = region["projection"]
    _require(
        projection["coverage"] == "complete"
        and projection["exported_target_atom_indices"] == heavy,
        "Incomplete or reordered binding site",
    )
    return dict(region)


def _support(reference, targets, site):
    offsets = np.linalg.norm(targets - reference, axis=1)
    gaps = np.linalg.norm(reference[:, None] - site[None, :], axis=2)
    _require(
        np.all(abs(offsets - 0.05) > 1e-12) and np.all(abs(gaps - 0.12) > 1e-12),
        "Ambiguous fixed probe boundary",
    )
    return offsets, (offsets < 0.05) & (gaps.min(axis=1) > 0.12)


def _previous():
    with _PILOT.open() as stream:
        return {
            row["source_id"]: row
            for row in csv.DictReader(stream)
            if row["source"] == "187L"
        }


def _check_topology(source, aligned):
    for element, fields in [
        (
            "atom",
            (
                "atom_name",
                "atom_type",
                "group_id",
                "group_name",
                "formal_charge",
                "atom_is_aromatic",
            ),
        ),
        ("bond", ("bonded_atom_pairs", "bond_order", "bond_is_aromatic")),
    ]:
        options = {field: True for field in fields}
        expected = msm.get(source, element=element, **options)
        observed = msm.get(aligned, element=element, **options)
        for a, b in zip(expected, observed, strict=True):
            np.testing.assert_array_equal(a, b)


def _measure(source, elastic, output):
    steps = list(msm.get(source, structure_id=True))
    times = puw.get_value(msm.get(source, time=True), to_unit="ps")
    named, pairs = _site(source)
    heavy = sorted(named)
    order = [heavy.index(j) for j in named]
    anchors = [j for j, (_, _, name) in zip(named, _KEYS, strict=True) if name in _FIT]
    binding = bmt.BindingSite.from_atoms(
        source={"owner": "MolSysMT", "id": "187L", "revision": f"sha256:{_PROTEIN}"},
        atom_indices=heavy,
        structure_indices=[0, 1, 2],
        chemical_state_indices=[0, 0, 0],
        name="187L mapped heavy atoms",
    )
    binding.save(output / "site.json")
    bonds = np.asarray(msm.get(source, element="bond", bonded_atom_pairs=True))
    _require(bonds.shape == (2657, 2), "Different protein connectivity")
    prior = _previous()
    rows = []
    n, h = np.asarray(pairs).T
    for branch, system, axis in [
        ("md", source, [0, 1, 2]),
        ("anm", elastic, [0, 0, 0]),
    ]:
        box = msm.get(system, box=True)
        lengths = _check_bonds(_xyz(system), bonds, None if box is None else _nm(box))
        aligned, transforms = _align(system, source, anchors)
        _check_topology(source, aligned)
        _require(
            _site(aligned) == (named, pairs)
            and list(msm.get(aligned, structure_chemical_state_index=True))
            == [0, 0, 0],
            "Different aligned site or chemical state",
        )
        xyz = _xyz(aligned)
        for index, transform in enumerate(transforms):
            if branch == "anm" and index == 0:
                continue
            member = branch if index else "static"
            key = f"{member}-{index}"
            step = steps[index] if branch == "md" else ""
            time = round(float(times[index]), 6) if branch == "md" else ""
            region = _region(binding, source, aligned, axis, index, heavy)
            (output / f"{key}-region.json").write_text(
                json.dumps(region, indent=2, allow_nan=False) + "\n"
            )
            targets, site = _geometry(aligned, index, heavy, pairs)
            query = _model(aligned, index, heavy, pairs, True, targets)
            query.metadata["comparison"] = dict(
                member=key,
                source_sha256=_PROTEIN,
                time_ps=time,
                mapping_sha256=_MAP,
                step=step,
                source_structure_index=axis[index],
                anchors=anchors,
                transform=transform,
                heavy=heavy,
                donor_pairs=pairs,
            )
            path = output / f"{key}.json"
            to_json(query, path)
            model = load_json(path)
            _require(
                model.ref_struct == index and model.metadata == query.metadata,
                "Lost receptor identity",
            )
            # Native sites follow provider order. Compare the old distance table in residue/name order.
            distances = _distances(model, targets, site)[:, order]
            if member == "static":
                reference, baseline = targets, distances
            changes = _changes(distances, baseline)
            if branch == "md":
                _require(
                    all(
                        prior[step][k] == v
                        for k, v in changes.items()
                        if k != "blocked_centers"
                    )
                    and int(prior[step]["blocked_centers"])
                    == changes["blocked_centers"],
                    "Automatic recognition differs from the 187L control",
                )
            shifts, support = _support(reference, targets, site)
            nh = np.linalg.norm(xyz[index, n] - xyz[index, h], axis=1)
            rows.append(
                dict(
                    member=key,
                    structure_index=index,
                    step=step,
                    time_ps=time,
                    fit_rmsd_nm=f"{transform['rmsd']:.9f}",
                    **{
                        f"{name}{number}_shift_nm": f"{d:.9f}"
                        for (number, name), d in zip(_SITE.items(), shifts, strict=True)
                    },
                    supported=int(support.sum()),
                    nh_min_nm=f"{min(nh):.9f}",
                    nh_max_nm=f"{max(nh):.9f}",
                    longest_bond_nm=f"{lengths[index].max():.9f}",
                    **changes,
                )
            )
    return rows


def _run(folder, output):
    import elastnetmt as enm

    output.mkdir()
    with (
        ackredit.session("Matched receptor comparison"),
        ackredit.capture("187L") as credits,
        enm.attribution(),
        phmt.attribution(),
    ):
        source = _receive(folder)
        before = _xyz(source).copy()
        rows = _measure(source, _sample(source, output), output)
        np.testing.assert_array_equal(before, _xyz(source))
    with (output / "comparison.csv").open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (output / "attribution.json").write_text(credits.attribution.to_json() + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Original MolSysMT #799 directory")
    parser.add_argument("output", type=Path)
    parser.add_argument("--unit", choices=["nm", "angstrom"], default="nm")
    args = parser.parse_args()
    # ElastNetMT validates the mechanical defaults even without refinement.
    with puw.context(
        standard_units=[args.unit, "ps", "radians", "K", "kJ/mol", "kJ/mol/nm", "1/ps"]
    ):
        _run(args.folder, args.output)


if __name__ == "__main__":
    main()
