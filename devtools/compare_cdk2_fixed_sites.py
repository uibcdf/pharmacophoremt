"""Rank the frozen CDK2 transfer poses by ring geometry and optional donor sites.

Run after check_cdk2_fixed_inputs. This stage uses the receptor, frozen
placements and input ledger only. The separate readback requires its SHA-256.
"""

import argparse
import csv
from hashlib import sha256
from itertools import groupby
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np

import pharmacophoremt as phmt
from devtools import check_cdk2_fixed_inputs as baseline
from devtools import compare_cdk2_placement as placement
from devtools import compare_cdk2_tilt as tilt
from devtools import compare_cdk2_transfer as transfer
from devtools import compare_secondary_acceptance as prior
from devtools import run_cdk2_pose_inspection as cdk
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.interaction_site import InteractionSite
from pharmacophoremt.interaction_site.shape import Sphere
from pharmacophoremt.screening import PoseEvaluator

_TEMPLATE = "5ee7b54b865e2aa15565cc4d66d4b4bd2ae270f8cd7ae4bb513c8361b8daec2c"
_FAMILIES = ("position", "directed")
_METHODS = ("contacts", "file", "disk", "geometry", *_FAMILIES)
_COUNTS = dict(zip(placement._ARMS, (332, 338, 353, 349), strict=True))


def _digest(path):
    return sha256(path.read_bytes()).hexdigest()


def _atoms(system):
    groups, names = msm.get(system, element="atom", group_index=True, atom_name=True)
    return [(int(g), n) for g, n in zip(groups, names, strict=True)]


def _map_template(groups, observed, expected):
    """Map the two ARG nitrogens according to the fixed peptide convention."""
    lookup = {key: i for i, key in enumerate(observed)}
    pairs = []
    for i, (group, name) in enumerate(expected):
        if groups[group] == "ARG":
            name = {"NH1": "NH2", "NH2": "NH1"}.get(name, name)
        pairs.append([i, lookup.get((group, name), -1)])
    if sorted(j for _, j in pairs) != list(range(len(observed))):
        raise ValueError("Incomplete or ambiguous peptide atom map")
    return pairs


def _receptor(root, reference):
    path = cdk._input(root, "pdb/1HCK.cif", transfer._SOURCES)
    source = msm.convert(str(path), to_form="molsysmt.MolSys")
    selected = msm.select(
        source,
        selection="group_id >= 41 and group_id <= 298 and chain_name == 'A' and group_type == 'amino acid'",
    )
    fragment = msm.extract(source, selection=selected)
    groups = msm.get(
        fragment,
        element="group",
        group_name=True,
        group_id=True,
        output_type="dictionary",
    )
    names, ids = groups["group_name"], groups["group_id"]
    if len(selected) != 2079 or list(map(int, ids)) != list(range(41, 299)):
        raise ValueError("Unexpected 1HCK chain A fragment")
    definition = msm.physchem.get_peptide_chemical_template(
        ["HIE" if n == "HIS" else n for n in names],
        n_terminal_state="ammonium",
        c_terminal_state="carboxylate",
    )
    provenance = definition["template_provenance"]
    if provenance["checksum"] != _TEMPLATE:
        raise ValueError("Changed peptide template")
    template = definition["template"]
    pairs = _map_template(names, _atoms(fragment), _atoms(template))
    normalized = msm.physchem.normalize_aromatic_bond_orders(fragment)
    prepared = msm.physchem.apply_chemical_template(
        normalized["molecular_system"],
        template=template,
        atom_correspondence=pairs,
        template_provenance=provenance,
    )["molecular_system"]
    raw = cdk._values(msm.get(source, coordinates=True))[0, selected]
    coords = cdk._values(msm.get(prepared, coordinates=True))[0]
    oxygen = reference["oxygen"]
    target = prior._read_length(reference["coordinates"], "coordinates")
    if (
        not np.array_equal(raw, coords)
        or _atoms(prepared) != _atoms(fragment)
        or _atoms(prepared)[324] != (40, "O")
        or names[40] != "GLU"
        or selected[324] != oxygen
        or oxygen != 611
        or not np.allclose(coords[322:325], target[609:612], atol=1e-8, rtol=0)
    ):
        raise ValueError("Changed 1HCK carbonyl identity or coordinates")
    return prepared, {
        "cif_sha256": _digest(path),
        "template_sha256": _TEMPLATE,
        "source_indices": list(map(int, selected)),
        "template_to_fragment": pairs,
    }


def _queries(root, primary, output):
    receptor, context = _receptor(root, primary)
    inventory = phmt.modeler.get_features(
        receptor, selection=[324], features=["hb acceptor"]
    )
    cache = msm.interactions.hbonds.get_hbond_site_directions(
        receptor,
        selection=[324],
        structure_indices=[0],
        chemical_state="reference",
        pbc=False,
    )
    if (
        cache["site_models"].tolist() != [2]
        or cache["status"].tolist() != [[1]]
        or cache["support_atom_indices"].tolist() != [324, 323, 322]
    ):
        raise ValueError("Missing Glu81 carbonyl geometry")
    generated = phmt.modeler.from_receptor_features(
        inventory,
        receptor_profile="donor_aromatic_carbonyl_experimental",
        donor_distances=[".30 nm"],
        aromatic_distances=[".35 nm"],
        acceptor_distances=[".30 nm"],
        acceptor_structure_position=0,
        acceptor_target_orientation="towards_receptor",
        radius=".10 nm",
        max_hypotheses=2,
        acceptor_directions=cache,
    )
    if not generated["complete"] or len(generated["models"]) != 2:
        raise ValueError("Expected exactly two Glu81 projections")
    context.update(
        origins=cdk._record(cdk._values(cache["origins"]), "origin"),
        directions=cache["directions"].tolist(),
        support_atom_indices=cache["support_atom_indices"].tolist(),
    )
    cdk._write(output / "receptor.json", context)
    for j, model in enumerate(generated["models"]):
        (donor,) = model.interaction_sites
        if donor.features != ["hb donor"] or donor.shape_name != "sphere and vector":
            raise ValueError("Unexpected complementary target")
        for family in _FAMILIES:
            query = phmt.io.load_json(root / "prepared/disk.json")
            query.name = f"1HCK ATP disk and optional Glu81 donor {family} {j}"
            shape = (
                donor.shape
                if family == "directed"
                else Sphere(center=donor.center, radius=donor.radius)
            )
            query.add_interaction_site(
                InteractionSite(
                    features=["hb donor"], shape=shape, essential=False, weight=1.0
                )
            )
            phmt.io.to_json(query, output / f"{family}-{j}.json")


def _ring_errors(features, disk, criteria):
    """Return every admissible ring, retaining both measurements on one record."""
    normal = puw.get_value(disk.normal, to_unit="dimensionless")
    center = puw.get_value(disk.center, to_unit="nm")
    radius = float(puw.get_value(disk.radius, to_unit="nm"))
    if not np.isclose(radius, 0.4, atol=1e-14, rtol=0):
        raise ValueError("Expected the 4 angstrom disk")
    rings = []
    for feature in features:
        axis = puw.get_value(feature["normal"], to_unit="dimensionless")
        delta = puw.get_value(feature["center"], to_unit="nm") - center
        distance = float(np.linalg.norm(delta))
        cosine = float(np.clip(abs(normal @ axis), 0, 1))
        if not np.isfinite([distance, cosine]).all():
            raise ValueError("Invalid aromatic geometry")
        if distance - radius > criteria[
            "position_comparison_relative_slack"
        ] * radius or cosine + criteria["angle_comparison_cosine_slack"] < np.cos(
            np.deg2rad(30)
        ):
            continue
        angle = float(np.rad2deg(np.arccos(cosine)))
        rings.append(
            {
                "atom_indices": feature["atom_indices"],
                "distance": puw.QuantityRecord.from_quantity(
                    puw.quantity(distance, "nm"), field="distance", unit="nm"
                ).to_dict(),
                "angle": puw.QuantityRecord.from_quantity(
                    puw.quantity(angle, "degree"), field="angle", unit="degree"
                ).to_dict(),
                "error": max(distance / radius, angle / 30),
            }
        )
    if not rings:
        raise ValueError("Lost an archived disk match")
    return rings


def _evaluate(system, index, disk, evaluators, pairs):
    native = {}
    supports = {}
    for family, alternatives in evaluators.items():
        native[family] = []
        supports[family] = []
        for j, evaluator in enumerate(alternatives):
            result = evaluator.evaluate(system, structure_index=index, pose_id=index)
            assignments = result["assignments"]
            if (
                result["status"] != "matched"
                or [a["site_index"] for a in assignments] not in ([0], [0, 1])
                or result["fit_value"] != len(assignments) / 2
            ):
                raise ValueError("Incomplete optional-site evaluation")
            if len(assignments) == 2:
                if assignments[1]["atom_indices"] not in pairs:
                    raise ValueError("Unmapped donor and hydrogen")
                supports[family].append(j)
            native[family].append(
                {"assignments": assignments, "fit_value": result["fit_value"]}
            )
    if not set(supports["directed"]).issubset(supports["position"]):
        raise ValueError("Direction passed without position")
    features = phmt.modeler.get_features(
        system, structure_index=index, features=["aromatic ring"]
    )["features"]
    rings = _ring_errors(features, disk, result["criteria"])
    if any(
        item["assignments"][0]["atom_indices"] not in [r["atom_indices"] for r in rings]
        for group in native.values()
        for item in group
    ):
        raise ValueError("Missing assigned ring")
    return {
        "structure_index": index,
        "ring_error": min(r["error"] for r in rings),
        "rings": rings,
        "support": supports,
        "native": native,
    }


def _orders(contact_order, evidence):
    """Retain all eligible indices with a deterministic final tie break."""
    rows = {row["structure_index"]: row for row in evidence}
    if (
        len(rows) != len(evidence)
        or sorted(contact_order) != sorted(rows)
        or any(not np.isfinite(row["ring_error"]) for row in evidence)
    ):
        raise ValueError("Missing, duplicate or invalid pose evidence")
    ordered = {}
    for method in _METHODS:
        if method == "contacts":
            # Preserve original order. Its ties are recovered from the input ledger below.
            ordered[method] = list(contact_order)
        elif method in ("file", "disk"):
            ordered[method] = sorted(rows)
        else:
            ordered[method] = sorted(
                rows,
                key=lambda i: (
                    method in _FAMILIES and not rows[i]["support"][method],
                    rows[i]["ring_error"],
                    i,
                ),
            )
    return ordered


def _tied_groups(orders, evidence, record):
    rows = {row["structure_index"]: row for row in evidence}
    closest = np.minimum(
        *(
            prior._read_length(record["measurements"][p]["minimum"], "minimum")
            for p in ("1HCK", "1HCL")
        )
    )

    def key(method, i):
        if method == "file":
            return i
        if method == "disk":
            return True
        if method == "contacts":
            left, right = (
                set(record["contacts"][p][i] or []) for p in ("1HCK", "1HCL")
            )
            return bool(left & right), bool(left | right), closest[i]
        supported = method in _FAMILIES and bool(rows[i]["support"][method])
        return supported, rows[i]["ring_error"]

    return {
        method: [
            group
            for group in (
                list(g) for _, g in groupby(order, key=lambda i: key(method, i))
            )
            if len(group) > 1
        ]
        for method, order in orders.items()
    }


def _select(root, inputs, digest, output):
    ledger = prior._load(inputs, digest)
    pins, records, data = baseline._open_inputs(root)
    if (
        ledger["manifest"] != baseline._MANIFEST
        or ledger["plan"] != baseline._PLAN
        or ledger["panel"].keys() != transfer._panel().keys()
    ):
        raise ValueError("Changed input receipt")
    _queries(root, data["1HCK"], output)
    evaluators = {
        family: [
            PoseEvaluator(
                phmt.io.load_json(output / f"{family}-{j}.json"),
                direction_tolerance="30 degrees",
                min_fit_value=0,
            )
            for j in range(2)
        ]
        for family in _FAMILIES
    }
    disk = phmt.io.load_json(root / "prepared/disk.json").interaction_sites[0].shape
    choices = []
    for arm, panel in records.items():
        results = {}
        count = 0
        for code, row in panel.items():
            bound = ledger["panel"][code]["files"][arm]
            name = f"freeze/{arm}/{code}.h5msm"
            system = msm.h5msm.read(root / name)
            if (
                bound["pose_sha256"] != pins[name]
                or tilt._coordinates(system, row) != bound["coordinates_sha256"]
                or bound["inspection"] != row["inspection"]
            ):
                raise ValueError(f"Changed fixed inputs in {name}")
            contact = row["inspection"]["order"]
            evidence = [
                _evaluate(system, i, disk, evaluators, row["pairs"])
                for i in sorted(contact)
            ]
            orders = _orders(contact, evidence)
            count += len(evidence)
            results[code] = {
                "evidence": evidence,
                "orders": orders,
                "ties": _tied_groups(orders, evidence, row),
            }
            choices.append(
                [
                    arm,
                    code,
                    len(contact),
                    *(" ".join(map(str, order[:5])) for order in orders.values()),
                ]
            )
            print(arm, code, len(contact), flush=True)
        if count != _COUNTS[arm]:
            raise ValueError(f"Changed eligible count for {arm}")
        cdk._write(output / f"{arm}.json", results)
    with (output / "choices.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["placement", "compound", "eligible", *_METHODS])
        writer.writerows(choices)
    files = {p.name: _digest(p) for p in sorted(output.iterdir())}
    cdk._write(output / "freeze.json", {"inputs_sha256": digest, "files": files})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("digest")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir()
    with (
        ackredit.session("CDK2 optional donor"),
        ackredit.capture("selection") as capture,
        phmt.attribution(),
        ackredit.scope("devtools.compare_cdk2_fixed_sites"),
    ):
        _select(args.archive, args.inputs, args.digest, args.output)
        tilt._credit_molsysmt("Glu81 preparation and positioned ligand features")
    (args.output / "attribution.json").write_text(capture.attribution.to_json() + "\n")
    print(_digest(args.output / "freeze.json"), "freeze.json")


if __name__ == "__main__":
    main()
