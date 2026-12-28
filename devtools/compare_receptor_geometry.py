"""Compare site-relative geometry on the archived 181L and 187L receptors."""

import argparse
import csv
from pathlib import Path

import ackredit
import bindingmt as bmt
import molsysmt as msm
import numpy as np

import pharmacophoremt as phmt
from devtools.annotate_181l_poses import _RECEIPT
from devtools.receive_181l_site_pilot import _json, _nm, _require, _sha256
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.interaction_site import InteractionSite
from pharmacophoremt.interaction_site.shape import Sphere
from pharmacophoremt.io import load_json, to_json
from pharmacophoremt.modeler import (
    from_receptor_features,
    get_excluded_volume_sites,
    get_features,
)

_GROMACS = {
    "187l.tpr": "82383a9080433a7f98d22597401e36a4466135ae9326fa8416d507f5affa6004",
    "187l.trr": "d27128c4e5155e81677d8e939cfb6645ab77982c2867a0824deeec0f91a72948",
}
_SITE = {"84": "LEU", "87": "VAL", "99": "ALA", "111": "VAL", "118": "LEU"}
_NAMES = {
    "LEU": "N CA C O CB CG CD1 CD2",
    "VAL": "N CA C O CB CG1 CG2",
    "ALA": "N CA C O CB",
}


_KEYS = [(i, g, n) for i, g in _SITE.items() for n in _NAMES[g].split()]


def _site(system):
    ids, groups, names, elements = msm.get(
        system,
        element="atom",
        group_id=True,
        group_name=True,
        atom_name=True,
        atom_type=True,
    )
    found = {}
    for j, key in enumerate(zip(ids, groups, names, strict=True)):
        if key in _KEYS:
            _require(
                key not in found and elements[j] == key[2][0], "Ambiguous site atom"
            )
            found[key] = j
    _require(set(found) == set(_KEYS), "Missing site atom")
    heavy = [found[key] for key in _KEYS]
    donors = [found[i, g, "N"] for i, g in _SITE.items()]
    neighbors = msm.get(
        system,
        element="atom",
        selection=donors,
        bonded_atoms=True,
        get_missing_bonds=False,
    )
    pairs = []
    for n, bonded in zip(donors, neighbors, strict=True):
        (h,) = [int(j) for j in bonded if elements[j] == "H"]
        _require(ids[n] == ids[h] and groups[n] == groups[h], "Unmapped N–H")
        pairs.append([n, h])
    return heavy, pairs


def _geometry(system, index, heavy, pairs):
    xyz = _nm(
        msm.get(system, element="atom", structure_indices=[index], coordinates=True)
    )[0]
    site = xyz[heavy]
    _require(np.isfinite(site).all(), "Non-finite site")
    n, h = np.asarray(pairs).T
    box = msm.get(system, structure_indices=[index], box=True)
    if box is not None:
        fractional = xyz[heavy + list(h)] @ np.linalg.inv(_nm(box)[0])
        _require(np.all(np.ptp(fractional, axis=0) < 0.5), "Check periodic site images")
    delta = xyz[h] - xyz[n]
    lengths = np.linalg.norm(delta, axis=1)
    _require(np.all((lengths > 0.07) & (lengths < 0.14)), "Check N–H geometry")
    vectors = msm.structure.get_vectors(
        system,
        selection=np.asarray(pairs),
        pairs=True,
        structure_indices=[index],
        pbc=False,
        output_type="dictionary",
    )
    target = xyz[n] + 0.30 * np.asarray(vectors["directions"])[0]
    np.testing.assert_allclose(
        target, xyz[n] + 0.30 * delta / lengths[:, None], atol=1e-12, rtol=0
    )
    return target, site


def _model(system, index, heavy, pairs, chemistry, targets):
    selection = sorted(heavy + [h for n, h in pairs])
    options = dict(selection=selection, structure_index=index)
    volumes = get_features(system, **options, features=["included volume"])
    _require(
        [f["atom_indices"] for f in volumes["features"]]
        == [[j] for j in sorted(heavy)],
        "Different heavy atom selection",
    )
    if chemistry:
        donors = get_features(system, **options, features=["hb donor"])
        _require(
            [f["atom_indices"] for f in donors["features"]] == pairs,
            "Unexpected donors",
        )
        generated = from_receptor_features(
            donors,
            receptor_profile="donor_aromatic_faces",
            donor_distances=["0.30 nm"],
            aromatic_distances=["0.35 nm"],
            radius="0.05 nm",
            max_hypotheses=1,
            excluded_volume_inventory=volumes,
            excluded_volume_radius="0.12 nm",
        )
        _require(generated["complete"], "Unexpected alternative query")
        (model,) = generated["models"]
        return model

    # Explicit geometry only. The partial TPR graph cannot certify donors.
    model = phmt.Pharmacophore(name="187L manual geometric probes", ref_struct=index)
    for center in targets:
        model.add_interaction_site(
            InteractionSite(
                Sphere(puw.quantity(center, "nm"), "0.05 nm"), "hb acceptor"
            )
        )
    # The GROMACS topology orders some side-chain atoms differently.
    sites = get_excluded_volume_sites(volumes, radius="0.12 nm")["interaction_sites"]
    by_atom = dict(zip(sorted(heavy), sites, strict=True))
    for atom in heavy:
        model.add_interaction_site(by_atom[atom])
    return model


def _distances(model, targets, site):
    sites = model.interaction_sites
    _require(
        [s.features for s in sites]
        == [["hb acceptor"]] * 5 + [["excluded volume"]] * 35,
        "Unexpected probe or exclusion",
    )
    centers = np.stack([_nm(s.center) for s in sites])
    np.testing.assert_allclose(centers, np.vstack([targets, site]), rtol=0, atol=1e-12)
    np.testing.assert_allclose(
        [_nm(s.radius) for s in sites], [0.05] * 5 + [0.12] * 35, rtol=0, atol=1e-12
    )
    return np.linalg.norm(centers[:5, None] - centers[None, 5:], axis=-1)


def _members(root):
    receipt = _json(_RECEIPT)
    data = bmt.read_site_ensemble(
        root / "ensemble.json",
        manifest_sha256=receipt["manifest_sha256"],
        experimental=True,
    )
    members = sorted(
        data["members"],
        key=lambda m: data["occurrences"][m["id"]]["archive_structure_index"],
    )
    _require(
        len(members) == 4
        and members[0]["id"]
        == data["reference_occurrence_id"]
        == receipt["reference_occurrence_id"],
        "Unexpected 181L reference",
    )
    for i, member in enumerate(members):
        key = member["id"]
        info = data["occurrences"][key]
        system = msm.h5msm.read(str(root / member["directory"] / "receptor.h5msm"))
        heavy, pairs = _site(system)
        _require(
            info["archive_structure_index"] == i
            and info["structure_index"] == 0
            and info["chemical_state_index"] == 0
            and info["ordered_site_atom_indices"] == heavy,
            "Unexpected 181L occurrence",
        )
        yield (
            system,
            heavy,
            pairs,
            dict(
                source="181L",
                member=i,
                structure_index=0,
                source_id=key,
                time_ps="",
                chemistry="recognized",
            ),
        )
    demo = msm.systems["187L GROMACS"]
    paths = [demo[name] for name in _GROMACS]
    for path, digest in zip(paths, _GROMACS.values(), strict=True):
        _require(_sha256(Path(path)) == digest, "Different MD input")
    system = msm.convert(paths, to_form="molsysmt.MolSys")
    heavy, pairs = _site(system)
    ids = list(msm.get(system, structure_id=True))
    times = puw.get_value(msm.get(system, time=True), to_unit="ps")
    _require(ids == ["0", "10", "20"], "Different trajectory steps")
    np.testing.assert_allclose(times, [0, 0.01, 0.02], rtol=0, atol=1e-9)
    for i, key in enumerate(ids):
        yield (
            system,
            heavy,
            pairs,
            dict(
                source="187L",
                member=i,
                structure_index=i,
                source_id=key,
                time_ps=round(float(times[i]), 6),
                chemistry="manual_geometry",
            ),
        )


def _changes(distances, baseline):
    delta = distances - baseline
    i, j = np.unravel_index(np.argmax(abs(delta)), delta.shape)
    group, name, atom = _KEYS[j]
    probe_id = list(_SITE)[i]
    return dict(
        rms_change_nm=f"{np.sqrt(np.mean(delta**2)):.9f}",
        max_change_nm=f"{abs(delta[i, j]):.9f}",
        probe=f"{_SITE[probe_id]}{probe_id}" if delta[i, j] else "",
        exclusion=f"{name}{group}-{atom}" if delta[i, j] else "",
        signed_change_nm=f"{delta[i, j]:.9f}",
        blocked_centers=int((distances < 0.12).any(axis=1).sum()),
    )


def _run(root, output):
    output.mkdir()
    rows, baselines = [], {}
    with (
        ackredit.session("Flexible receptor controls"),
        ackredit.capture("Site models") as credits,
        phmt.attribution(),
    ):
        for system, heavy, pairs, row in _members(root):
            index = row["structure_index"]
            targets, site = _geometry(system, index, heavy, pairs)
            model = _model(
                system, index, heavy, pairs, row["chemistry"] == "recognized", targets
            )
            model.metadata["pilot"] = dict(**row, heavy_indices=heavy, nh_pairs=pairs)
            path = output / f"{row['source']}-{row['member']}.json"
            to_json(model, path)
            reopened = load_json(path)
            _require(
                reopened.ref_struct == index and reopened.metadata == model.metadata,
                "Lost source",
            )
            distances = _distances(reopened, targets, site)
            baseline = baselines.setdefault(row["source"], distances)
            rows.append(row | _changes(distances, baseline))
    with (output / "geometry.csv").open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (output / "attribution.json").write_text(credits.attribution.to_json() + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ensemble", type=Path, help="BindingMT 181l-site-ensemble-0.1")
    parser.add_argument("output", type=Path)
    parser.add_argument("--unit", choices=["nm", "angstrom"], default="nm")
    args = parser.parse_args()
    with puw.context(standard_units=[args.unit, "ps"]):
        _run(args.ensemble, args.output)


if __name__ == "__main__":
    main()
