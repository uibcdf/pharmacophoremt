"""Extract the two fixed L99A crystal poses for the flexible receptor cookbook.

Use the original 2026-12-04 PHMT state challenge directory. The deposited
coordinates, ligand graphs and previously used maps are checked before export.
"""

import argparse
import csv
import json
from hashlib import file_digest
from pathlib import Path

import gemmi
import molsysmt as msm
import numpy as np
from rdkit import Chem

from devtools.audit_l99a_indole_geometry import _CPU, _F_HELIX, _PROTEIN, _alpha_carbons
from pharmacophoremt import pyunitwizard as puw

_MANIFEST = "c183829f0a88866ad92285eb6f9cf02aa558c25f16ca7f928a082c72fda39161"
_POSES = {
    "4W52": ("BNZ", ".", "c1ccccc1", "C1 C2 C3 C4 C5 C6"),
    "4W59": (
        "3GZ",
        "A",
        "CCCCCCc1ccccc1",
        "CAA CAG CAH CAI CAJ CAK CAL CAE CAC CAB CAD CAF",
    ),
}


def _check(value, message):
    if not value:
        raise ValueError(message)


def _digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def _xyz(system):
    return puw.get_value(
        msm.get(system, element="atom", coordinates=True), to_unit="nm"
    )[0]


def _key(residue, group, atom):
    return f"{group}{residue}-{atom}"


def _pose(block, accession, atoms, aligned):
    """Check the label order of the two carbon-only graphs against the deposit."""
    ligand, alt, smiles, names = _POSES[accession]
    labels = names.split()
    graph = Chem.MolFromSmiles(smiles)
    expected = {
        frozenset(
            [labels[b.GetBeginAtomIdx()], labels[b.GetEndAtomIdx()]]
        ): b.GetIsAromatic()
        for b in graph.GetBonds()
    }
    bonds = block.find(
        "_chem_comp_bond.",
        ["comp_id", "atom_id_1", "atom_id_2", "pdbx_aromatic_flag", "value_order"],
    )
    actual = {
        frozenset([i, j]): aromatic == "Y"
        for name, i, j, aromatic, order in bonds
        if name == ligand
        and i in labels
        and j in labels
        and (aromatic == "Y" or order == "sing")
    }
    _check(
        expected == actual and len(atoms) == len(labels),
        "Changed ligand bonds or atom count",
    )
    ordered = []
    for name in labels:
        index, observed_alt, occupancy = atoms[name]
        _check(
            observed_alt == alt and occupancy == 0.70, "Unexpected ligand occurrence"
        )
        ordered.append(index)
    return ligand, dict(
        accession=accession,
        alt_id=alt,
        occupancy=0.70,
        smiles=smiles,
        atoms=labels,
        coordinates_nm=aligned[ordered].tolist(),
    )


def _atom_table(system, block, accession, branch):
    """Verify every selected coordinate independently from the original mmCIF."""
    indices = msm.select(system, selection=_PROTEIN + ' and atom_type!="H"')
    ids, groups, names = msm.get(
        system, element="atom", group_id=True, group_name=True, atom_name=True
    )
    protein = {_key(ids[i], groups[i], names[i]): int(i) for i in indices}
    _check(
        len(indices) == len(protein) == {"4W52": 1287, "4W59": 1295}[accession],
        "Invalid protein map",
    )
    ligand = _POSES[accession][0]
    ligand_ids = msm.select(
        system, selection=f'group_name=="{ligand}" and group_id==200 and atom_type!="H"'
    )
    by_name = {names[i]: int(i) for i in ligand_ids}
    _check(len(ligand_ids) == len(by_name), "Duplicate ligand atoms")
    table = block.find(
        "_atom_site.",
        [
            "group_PDB",
            "auth_asym_id",
            "auth_seq_id",
            "auth_comp_id",
            "auth_atom_id",
            "type_symbol",
            "label_alt_id",
            "occupancy",
            "Cartn_x",
            "Cartn_y",
            "Cartn_z",
        ],
    )
    atoms, coordinates = {}, {}
    for kind, chain, number, group, name, element, alt, occupancy, x, y, z in table:
        if chain != "A" or element == "H":
            continue
        if kind == "ATOM":
            selected = branch if 106 <= int(number) <= 114 else "A"
            if alt not in (".", selected):
                continue
            if accession == "4W59" and 106 <= int(number) <= 114 and alt != ".":
                _check(
                    float(occupancy) == {"A": 0.70, "B": 0.30}[selected],
                    "Changed helix occupancy",
                )
            index = protein[_key(number, group, name)]
        elif group == ligand and number == "200":
            _check(element == "C", "Unexpected ligand element")
            index = by_name[name]
            atoms[name] = (index, alt, float(occupancy))
        else:
            continue
        _check(index not in coordinates, "Ambiguous deposited atom")
        coordinates[index] = [float(x), float(y), float(z)]
    _check(
        set(coordinates) == set(protein.values()) | set(by_name.values()),
        "Incomplete atom map",
    )
    np.testing.assert_allclose(
        _xyz(system)[list(coordinates)] * 10,
        list(coordinates.values()),
        atol=1e-9,
        rtol=0,
    )
    return protein, atoms


def _extract(archive):
    manifest = archive / "SHA256SUMS"
    _check(_digest(manifest) == _MANIFEST, "Unexpected state challenge archive")
    for entry in manifest.read_text().splitlines():
        sha, name = entry.split(maxsplit=1)
        _check(_digest(archive / name) == sha, f"Changed input {name}")
    inputs = archive / "inputs"
    original = json.loads((archive / "run/result.json").read_text())
    settings = original["settings"]
    original_query = json.loads((inputs / "query-000.json").read_text())
    _check(original_query["units"]["length"] == "nm", "Unexpected 181L units")
    disk, *old = original_query["interaction_sites"]
    _check(
        disk["features"] == ["aromatic ring"]
        and disk["essential"]
        and disk["shape"]["type"] == "disk"
        and disk["shape"]["radius"] == 0.40,
        "Unexpected aromatic query",
    )
    site = [
        _key(i, g, n)
        for chain, i, g, n in settings["ordered_atom_keys"]
        if chain == "A"
    ]
    _check(
        len(set(site)) == len(old) == len(site) == 35
        and all(s["shape"]["radius"] == 0.12 for s in old),
        "Changed local exclusions",
    )
    reference = msm.convert(inputs / "receptor.h5msm", to_form="molsysmt.MolSys")
    ca0 = _alpha_carbons(reference)
    maps = {}
    systems = {}
    for code, source in original["sources"].items():
        s = msm.convert(inputs / f"{code}.cif", to_form="molsysmt.MolSys")
        for residue, choice in source["selected_protein_alternates"].items():
            msm.build.solve_atoms_with_alternate_location(
                s,
                selection=f'{_PROTEIN} and group_id=="{residue}"',
                location_id=choice["alt_id"],
            )
        maps[code] = _alpha_carbons(s)
        if code in _POSES:
            systems[code] = s
    common = set(ca0).intersection(*maps.values())
    core = sorted(key for key in common if key[0] not in _F_HELIX)
    _check(len(core) == settings["core_alpha_carbon_count"] == 150, "Changed fit set")
    models, poses, transforms = {}, {}, {}
    for code, system in systems.items():
        block = gemmi.cif.read_file(str(inputs / f"{code}.cif")).sole_block()
        fit = msm.structure.least_rmsd_fit(
            system,
            selection_fit=[maps[code][k] for k in core],
            reference_molecular_system=reference,
            reference_selection_fit=[ca0[k] for k in core],
            precision="double",
            return_report=True,
            **_CPU,
        )
        _check(fit["report"]["status"] == "ok", "Alignment failed")
        (transform,) = fit["report"]["transforms"]
        _check(
            transform["length_unit"] == "nm" and transform["structure_index"] == 0,
            "Unexpected transform",
        )
        transforms[code] = transform
        center = np.array(transform["rotation_center"])
        rotation = np.array(transform["rotation"])
        np.testing.assert_allclose(rotation @ rotation.T, np.eye(3), rtol=0, atol=1e-11)
        _check(np.linalg.det(rotation) > 0, "Improper rotation")
        for branch in ["A", "B"] if code == "4W59" else ["A"]:
            if branch == "B":
                residues = [str(i) for i in range(106, 115)]
                selected = msm.select(
                    system, selection=f"{_PROTEIN} and group_id in {residues}"
                )
                _check(
                    len(selected) == 59, "Expected the 4W59 F-helix alternate selection"
                )
                msm.build.solve_atoms_with_alternate_location(
                    system, selection=selected, location_id="B"
                )
            protein, atoms = _atom_table(system, block, code, branch)
            xyz = (
                (_xyz(system) - center) @ rotation.T + center + transform["translation"]
            )
            if branch == "A":
                np.testing.assert_allclose(
                    xyz, _xyz(fit["molecular_system"]), atol=1e-11, rtol=0
                )
                ligand, data = _pose(block, code, atoms, xyz)
                poses[ligand] = data
                saved = json.loads((archive / f"run/query-{code}.json").read_text())
                observed = [
                    s["shape"]["center"] for s in saved["interaction_sites"][1:]
                ]
                np.testing.assert_allclose(
                    xyz[[protein[k] for k in site]], observed, atol=1e-9, rtol=0
                )
            models[f"{code}-{branch}"] = {k: xyz[i] for k, i in protein.items()}
    return (
        dict(disk=disk["shape"], exclusion_radius_nm=0.12, site=site, poses=poses),
        models,
        transforms,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data, models, transforms = _extract(args.archive)
    args.output.mkdir()
    for name, records in [("poses", data), ("transforms", transforms)]:
        (args.output / f"{name}.json").write_text(
            json.dumps(records, indent=2, allow_nan=False) + "\n"
        )
    with (args.output / "protein.csv").open("x", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["member", "atom", "x_nm", "y_nm", "z_nm"])
        for member, atoms in models.items():
            for key, point in atoms.items():
                writer.writerow([member, key, *[f"{x:.13f}" for x in point]])


if __name__ == "__main__":
    main()
