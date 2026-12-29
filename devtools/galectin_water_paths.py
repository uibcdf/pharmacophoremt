"""Inspect the ten supplied galectin-3 geometries. See the #203 protocol.

The input and conventions here are specific to Choutka's thiolactose sample.
The carrier supplies the atom axis and coordinates. MolSysMT builds and checks
the declared chemistry. The combined REST2 extract has no usable timeline.
"""

import argparse
import hashlib
import json
from importlib.metadata import version
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np
from molsysmt.native import Structures
from rdkit import Chem

import pharmacophoremt as phmt
from pharmacophoremt import pyunitwizard as puw

_INPUTS = {
    "solvated_system.prmtop": "d508d0332104472d67fc4dba03800a46cf70bd48de47491a62426e66eeb156e5",
    "solvated_system.pdb": "aa98baf86da3473f863a182dc77a39c89f7fa5e3eca80400dc51282c942f8545",
    "thiolactose.sdf": "26efa3023784ad86a4ea5cd3d6dafe3750b345cc14fdcf9223c92ace4ab199cd",
    "rest_thiolactose_combined_10frames.dcd": "323d61fa6c3aa3609060c4d5d4a02d714ecae549cadc704611b27401c9628f1e",
}
_LIGAND = list(range(2230, 2275))
_OXYGENS = np.arange(2275, 23767, 3)
_ROWS = list(range(10))


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _pairs(system):
    pairs = msm.get(system, element="bond", bonded_atom_pairs=True)
    return {tuple(sorted(pair)) for pair in pairs}


def _keys(system):
    columns = msm.get(
        system, element="atom", atom_name=True, group_index=True, atom_type=True
    )
    return list(zip(*columns, strict=True))


def _protein(source, keys):
    sequence = list(msm.get(source, element="group", group_name=True)[:138])
    for number in (158, 208, 217, 223):
        i = number - 113
        _require(sequence[i] == "HIS", "Unexpected histidine position")
        sequence[i] = "HIE" if number == 223 else "HID"
    protein = msm.physchem.get_peptide_chemical_template(
        sequence, "ammonium", "carboxylate", hydrogen_policy="explicit_atoms"
    )["template"]
    lookup = {key: i for i, key in enumerate(keys[:2230])}
    lookup["H3", 0, "H"] = lookup.pop(("H", 0, "H"))
    mapped = [lookup[key] for key in _keys(protein)]
    _require(sorted(mapped) == list(range(2230)), "Incomplete or ambiguous protein map")
    return protein, mapped


def _nm(q):
    return np.asarray(puw.get_value(q, to_unit="nm"))


def _prepare(root):
    for name, sha in _INPUTS.items():
        _require(
            hashlib.sha256((root / name).read_bytes()).hexdigest() == sha,
            f"Changed {name}",
        )
    source = msm.convert(
        [
            str(root / "solvated_system.prmtop"),
            str(root / "rest_thiolactose_combined_10frames.dcd"),
        ],
        to_form="molsysmt.MolSys",
    )
    xyz = _nm(msm.get(source, coordinates=True))
    box = _nm(msm.get(source, box=True))
    _require(
        xyz.shape == (10, 23767, 3) and np.isfinite(xyz).all(), "Incomplete coordinates"
    )
    _require(
        box.shape == (10, 3, 3) and (np.linalg.det(box) > 0).all(), "Invalid boxes"
    )
    return _map_graph(root, source, xyz, box, periodic=False)


def _map_graph(root, source, xyz, box, *, periodic):
    keys = _keys(source)
    elements = np.array([key[2] for key in keys])
    waters = _OXYGENS[:, None] + [0, 1, 2]
    _require(np.all(elements[waters] == ["O", "H", "H"]), "Different water order")
    _require(
        list(msm.select(source, selection='group_name=="UNK"')) == _LIGAND,
        "Changed ligand",
    )
    protein, indices = _protein(source, keys)
    ligand = msm.convert(
        str(root / "thiolactose.sdf"),
        to_form="molsysmt.MolSys",
        stereo_engine="rdkit",
        discard_properties=True,
    )
    aromatic = msm.physchem.get_aromaticity(ligand)
    msm.set(
        ligand, element="atom", atom_is_aromatic=aromatic["atom_is_aromatic"].tolist()
    )
    msm.set(
        ligand, element="bond", bond_is_aromatic=aromatic["bond_is_aromatic"].tolist()
    )

    # Verify even the molecules that will lie outside the local analysis.
    pairs = _pairs(source)
    expected = {tuple(sorted((indices[i], indices[j]))) for i, j in _pairs(protein)}
    expected.update((_LIGAND[i], _LIGAND[j]) for i, j in _pairs(ligand))
    expected.update((o, h) for o, h1, h2 in waters for h in (h1, h2))
    _require(expected == pairs, "Template, hydrogen parent or partition mismatch")
    bonds = np.array(sorted(pairs))
    xh = bonds[(elements[bonds] == "H").any(axis=1)]
    dh = np.linalg.norm(xyz[:, xh[:, 0]] - xyz[:, xh[:, 1]], axis=-1)
    _require((dh > 0).all() and dh.max() < 0.15, "Cannot bound two legs within 0.80 nm")

    # H–A < 0.25 nm. Two D–A steps from any ligand atom span < 0.80 nm.
    distances = msm.structure.get_distances(
        source,
        selection=_LIGAND,
        selection_2=_OXYGENS,
        pbc=periodic,
        parallel=False,
        use_gpu=False,
        num_threads=1,
    )
    near = _OXYGENS[_nm(distances).min(axis=(0, 1)) < 0.80]
    graph = Chem.AddHs(Chem.MolFromSmiles(".".join(["O"] * len(near))))
    water = msm.convert(graph, to_form="molsysmt.MolSys")
    # RDKit indexes the O atoms first and then the two H atoms per oxygen.
    water_map = np.concatenate((near, (near[:, None] + [1, 2]).ravel()))
    axis = np.concatenate((indices, _LIGAND, water_map))
    for item, ids in [(protein, indices), (ligand, _LIGAND), (water, water_map)]:
        item.structures = Structures(
            coordinates=puw.quantity(xyz[:, ids], "nm"), box=puw.quantity(box, "nm")
        )
    system = msm.merge([protein, ligand, water])
    _require(
        np.array_equal(elements[axis], msm.get(system, element="atom", atom_type=True)),
        "Changed elements",
    )
    keep = set(axis)
    mapped = {tuple(sorted((axis[i], axis[j]))) for i, j in _pairs(system)}
    _require(
        mapped == {(i, j) for i, j in pairs if i in keep or j in keep},
        "Changed merged bonds",
    )
    for field, ref in (("coordinates", xyz[:, axis]), ("box", box)):
        np.testing.assert_allclose(
            _nm(msm.get(system, **{field: True})), ref, atol=1e-12, rtol=0
        )
    sites = msm.physchem.get_water_sites(system)["water_atom_indices"]
    np.testing.assert_array_equal(axis[sites], near[:, None] + [0, 1, 2])
    return source, system, axis, keys, float(dh.max())


def _trace(system, axis, order, pbc, indices=_ROWS):
    result = msm.interactions.water_bridges.get_water_bridges(
        system,
        selection=_LIGAND,
        selection_mode="incident",
        order=order,
        hbond_method="baker_hubbard",
        pbc=pbc,
    )
    _require(
        result.evaluated_structure_indices.tolist() == indices, "Missing observation"
    )
    traces = [[] for _ in indices]
    for i, j in zip(
        result.occurrence_structures, result.occurrence_relations, strict=True
    ):
        roles = {
            p["role"]: int(axis[p["atom_indices"].item()])
            for p in result.relation(j)["participants"]
        }
        path = [
            tuple(roles[f"leg_{k}_{r}"] for r in ("donor", "hydrogen", "acceptor"))
            for k in range(1, order + 2)
        ]
        if not set(path[0][::2]).intersection(_LIGAND):
            path.reverse()
        traces[i].append(tuple(path))
    return [sorted(paths) for paths in traces]


def _signature(path):
    # Traverse from the ligand, keeping the chemical direction of every leg.
    d, _, a = path[0]
    _require((d in _LIGAND) != (a in _LIGAND), "Missing ligand endpoint")
    ligand, water = (d, a) if d in _LIGAND else (a, d)
    for left, _, right in path[1:]:
        _require(water >= 2275 and water in (left, right), "Disconnected water path")
        water = right if left == water else left
    _require(water < 2275, "Missing second endpoint")
    return ligand, water, ligand != d, water != path[-1][0]


def _features(system, axis, indices=_ROWS):
    bonds = msm.interactions.hbonds.get_hbonds(
        system,
        selection=_LIGAND,
        selection_2=list(range(2275, len(axis))),
        selection_mode="between",
        method="baker_hubbard",
        pbc=False,
    )
    _require(
        bonds.evaluated_structure_indices.tolist() == indices,
        "Incomplete ligand contacts",
    )
    features = []
    for i in indices:
        model = phmt.modeler.from_interactions(
            system, bonds, ligand_selection=_LIGAND, structure_index=i
        )
        features.append(
            sorted(
                [site.features[0], *site.metadata["atom_indices"]]
                for site in model.interaction_sites
            )
        )
    return features


def _observations(system, axis, indices=_ROWS):
    features = _features(system, axis, indices)
    rows = [
        {"structure_index": i, "features": features[i], "paths": [], "ligand_only": []}
        for i in indices
    ]
    for order in (1, 2):
        direct = _trace(system, axis, order, False, indices)
        periodic = _trace(system, axis, order, True, indices)
        _require(periodic == direct, "Recheck image-dependent paths")
        for row, paths in zip(rows, direct, strict=True):
            for path in paths:
                ligand, receptor, acceptor, _ = _signature(path)
                if receptor in _LIGAND:
                    row["ligand_only"].append(path)
                    continue
                feature = (
                    ["hb acceptor", ligand]
                    if acceptor
                    else ["hb donor", ligand, path[0][1]]
                )
                _require(feature in row["features"], "Unmatched ligand role")
                row["paths"].append(path)
    return rows


def _endpoint_check(system, axis, rows):
    # A separate eligibility check on the two solutes, preserving all raw paths.
    sites = msm.interactions.hbonds.get_hbond_sites(
        system, method="smarts_donor_acceptor", selection=list(range(2275))
    )
    donors = {tuple(pair) for pair in axis[sites["donor_hydrogen_pairs"]]}
    acceptors = set(axis[sites["acceptor_atom_indices"]])
    for row in rows:
        row["failed_endpoint_check"] = [
            j
            for j, path in enumerate(row["paths"])
            if any(
                (d < 2275 and (d, h) not in donors) or (a < 2275 and a not in acceptors)
                for d, h, a in (path[0], path[-1])
            )
        ]


def _choose(rows, anchor):
    supports = {}
    for row in rows[:5]:
        for path in row["paths"]:
            if len(path) == 2:
                supports.setdefault(_signature(path), set()).add(row["structure_index"])
    eligible = [key for key, ids in supports.items() if anchor in ids]
    if not eligible:
        return None
    key = min(eligible, key=lambda k: (-len(supports[k]), k))
    oxygens = [
        max(p[0][::2])
        for p in rows[anchor]["paths"]
        if len(p) == 2 and _signature(p) == key
    ]
    return key, min(oxygens)


def _site(source, rows):
    for i in range(5):
        selected = _choose(rows, i)
        if selected is not None:
            break
    else:
        return None
    key, oxygen = selected
    center = _nm(msm.get(source, coordinates=True))[i, oxygen]
    fixed = puw.quantity(np.tile(center, (10, 1, 1)), "nm")
    distances = _nm(
        msm.structure.get_distances(
            fixed,
            molecular_system_2=source,
            selection_2=_OXYGENS,
            pbc=False,
            parallel=False,
            use_gpu=False,
            num_threads=1,
        )
    )[:, 0]
    _require(np.isfinite(distances).all(), "Missing water position")
    for radius in (0.10, 0.12, 0.14):
        _require((abs(distances - radius) > 1e-8).all(), "Review site boundary")
    # Keep all candidates through the largest radius and any matching bridge elsewhere.
    for row, d in zip(rows, distances, strict=True):
        matching = {
            max(p[0][::2]) for p in row["paths"] if len(p) == 2 and _signature(p) == key
        }
        row["oxygen_nm"] = [
            [int(o), round(float(distance), 8)]
            for o, distance in zip(_OXYGENS, d, strict=True)
            if distance < 0.14 or o in matching
        ]
    return {
        "anchor": i,
        "oxygen": oxygen,
        "center_nm": np.round(center, 8).tolist(),
        "ligand": key[0],
        "protein": key[1],
        "ligand_accepts": key[2],
        "protein_accepts": key[3],
    }


def _run(root):
    source, system, axis, keys, dh_max = _prepare(root)
    rows = _observations(system, axis)
    _endpoint_check(system, axis, rows)
    site = _site(source, rows)
    names = msm.get(source, element="group", group_name=True)
    used = sorted(
        {
            atom
            for row in rows
            for path in row["paths"]
            for leg in path
            for atom in leg
            if atom < 2230
        }
    )
    labels = {
        str(i): f"{names[keys[i][1]]}{keys[i][1] + 113} {keys[i][0]}" for i in used
    }
    projection = {
        "source": "https://doi.org/10.5281/zenodo.20086271",
        "case": "galectin_water_paths_20261228",
        "protein_atoms": labels,
        "ligand_atoms": {str(i): keys[i][0] for i in _LIGAND},
        "selected_waters": (len(axis) - 2275) // 3,
        "max_xh_nm": round(dh_max, 8),
        "site": site,
        "structures": rows,
    }
    return projection, axis


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--unit", choices=("nm", "angstrom"), default="nm")
    args = parser.parse_args()
    units = [args.unit, "ps", "radians", "K", "kJ/mol", "kJ/mol/nm", "1/ps"]
    with (
        puw.context(standard_units=units),
        ackredit.session("Galectin water paths"),
        ackredit.capture("Mapped contacts") as capture,
        phmt.attribution(),
    ):
        projection, axis = _run(args.inputs)
    packages = [
        "pharmacophoremt",
        "molsysmt",
        "rdkit",
        "mdtraj",
        "openmm",
        "numpy",
        "pyunitwizard",
        "ackredit",
    ]
    record = {
        "input_sha256": _INPUTS,
        "unit": args.unit,
        "versions": {p: version(p) for p in packages},
        "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "atom_indices_in_source": axis.tolist(),
        "attribution": json.loads(capture.attribution.to_json()),
    }
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "run.json").write_text(json.dumps(record, indent=2) + "\n")
    (args.output / "observations.json").write_text(
        json.dumps(projection, sort_keys=True) + "\n"
    )
    print(projection["site"])
    print("Structure, ligand features, bridges by order, paths within ligand")
    for row in projection["structures"]:
        print(
            row["structure_index"],
            len(row["features"]),
            *[sum(len(p) == k for p in row["paths"]) for k in (2, 3)],
            len(row["ligand_only"]),
        )


if __name__ == "__main__":
    main()
