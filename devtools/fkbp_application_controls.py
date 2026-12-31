"""Water alternatives, blind pose fixtures and independent-pair planning."""

import argparse
import json
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist
from scipy.stats import binom

from devtools.blind_redocking import _check, _select, _sha, _slots
from devtools.fkbp51_starting_waters import _CHOICES, _EVIDENCE

_STARTS = _EVIDENCE.with_name("fkbp51_starting_waters_20261231.json")
_CONTROL = {83: {"N"}, 84: {"N"}, 85: {"N"}, 91: {"OD1", "OD2"}}


def _variants(residue):
    atoms = [a for a in residue if not a.is_hydrogen() and a.occ > 0]
    alternatives = sorted({a.altloc for a in atoms if a.has_altloc()}) or [""]
    result = {}
    for label in alternatives:
        chosen = [a for a in atoms if not a.has_altloc() or a.altloc == label]
        if len({a.name for a in chosen}) != len(chosen):
            raise ValueError("Ambiguous atom in alternate")
        result[label] = {a.name: a.pos.tolist() for a in chosen}
    return result


def _audit(file, source, mode):
    import gemmi

    raw = file.read_bytes()
    if sha256(raw).hexdigest() != source[mode]["inventory"]["sha256"]:
        raise ValueError("Changed starting inventory")
    (chain,) = gemmi.read_structure(str(file))[0]
    (ligand,) = [r for r in chain if r.name == source["ligand"]]
    ligand_xyz = np.array([a.pos.tolist() for a in ligand if not a.is_hydrogen()])
    waters = {
        chain.name + str(r.seqid.num): r["O"][0].pos.tolist()
        for r in chain
        if r.name == "HOH"
    }
    site, control = source["site"], source["control"]
    if (site in waters) != (mode == "wet"):
        raise ValueError("Unexpected site occupancy")
    local = {}
    fixed = []
    total = 1
    for r in chain:
        if r.het_flag != "A":
            continue
        variants = _variants(r)
        total *= len(variants)
        assessments = {}
        for label, atoms in variants.items():
            xyz = list(atoms.values())
            d = float(cdist(xyz, ligand_xyz).min())
            dw = float(cdist(xyz, [waters[site]]).min()) if mode == "wet" else None
            dc = float(cdist(xyz, [waters[control]]).min())
            i = r.seqid.num
            partner = None
            if i in _CONTROL:
                partner = min(
                    float(np.linalg.norm(np.subtract(atoms[a], waters[control])))
                    for a in _CONTROL[i]
                )
            assessments[label] = dict(
                ligand_A=round(d, 6),
                site_A=None if dw is None else round(dw, 6),
                control_A=round(dc, 6),
                contact_A=None if partner is None else round(partner, 6),
                clash=d < 2 or (dw is not None and dw < 2),
                near=min(d, dc, dw if dw is not None else np.inf) <= 5,
                retained=partner is None or partner <= 3.5,
            )
        if len(variants) > 1 and any(x["near"] for x in assessments.values()):
            local[r.name + str(i)] = assessments
        elif len(variants) == 1:
            fixed.append(next(iter(assessments.values())))
    # A distant alternative has no ligand, site or control neighbor.
    if sum(a["contact_A"] is not None for a in fixed) != 4:
        raise ValueError("Review alternate control partners")
    valid = 0
    count = 0
    retained = 0
    for choices in product(*(list(group.values()) for group in local.values())):
        combined = fixed + list(choices)
        valid += int(not any(a["clash"] for a in combined))
        retained += int(all(a["retained"] for a in combined))
        count += 1
    return dict(
        residue_combinations=total,
        local_combinations=count,
        without_short_protein_contacts=valid,
        retained=retained,
        local=local,
        short_ligand_water=source[mode]["short_contact"],
        control_distances_A=[
            a["contact_A"] for a in fixed if a["contact_A"] is not None
        ],
    )


def _materialize(file, groups, output):
    """Select whole local residue alternatives and preserve all other rows."""
    import gemmi

    table = (
        gemmi.cif.read_file(str(file)).sole_block().find_mmcif_category("_atom_site.")
    )
    names = [tag.split(".")[1] for tag in table.tags]
    inventories = []
    for labels in product(*(sorted(g) for g in groups.values())):
        choices = dict(zip(groups, labels, strict=True))
        doc = gemmi.cif.Document()
        dest = doc.add_new_block("local").init_loop("_atom_site.", names)
        for row in table:
            fields = list(row)
            a = dict(zip(names, fields, strict=True))
            key = a["auth_comp_id"] + a["auth_seq_id"]
            if key in choices and a["label_alt_id"] not in (".", "?", choices[key]):
                continue
            dest.add_row(fields)
        path = output / (file.stem + "-" + "".join(labels) + ".cif")
        doc.write_file(str(path))
        original = gemmi.read_structure(str(file))[0][0]
        recorded = gemmi.read_structure(str(path))[0][0]

        def inventory(chain, select):
            return [
                (r.seqid.num, r.name, a.name, a.altloc, a.occ, a.pos.tolist())
                for r in chain
                for a in r
                if not select
                or not a.has_altloc()
                or choices.get(r.name + str(r.seqid.num), a.altloc) == a.altloc
            ]

        if inventory(original, True) != inventory(recorded, False):
            raise ValueError("Changed atom choice, occupancy or position")
        inventories.append(dict(file=path.name, sha256=_sha(path), choices=choices))
    return inventories


def _water(folder, output):
    output.mkdir()
    baseline = json.loads(_STARTS.read_text())
    results = {}
    for name in _CHOICES:
        files = {m: folder / f"{name}-{m}.cif" for m in ("wet", "depleted")}
        data = {m: _audit(file, baseline[name], m) for m, file in files.items()}
        for m, file in files.items():
            data[m]["variants"] = _materialize(file, data[m]["local"], output)
        if [r["choices"] for r in data["wet"]["variants"]] != [
            r["choices"] for r in data["depleted"]["variants"]
        ]:
            raise ValueError("Wet and depleted alternatives cannot be paired")
        results[name] = data
    return results


def _power(n, discordance, gain=0.10):
    """Exact unconditional power of the two-sided binomial test on discordances."""
    if (
        not 0 < discordance <= 1
        or abs(gain) > discordance
        or type(n) is not int
        or n <= 0
    ):
        raise ValueError("Invalid independent-pair scenario")
    d = np.arange(n + 1)
    p = (discordance + gain) / (2 * discordance)
    # Largest integer c with 2*P(X<=c) <= 0.05 under the conditional null.
    c = binom.ppf(0.025, d, 0.5)
    c -= binom.cdf(c, d, 0.5) > 0.025
    rejection = binom.cdf(c, d, p) + binom.sf(d - c - 1, d, p)
    return float(binom.pmf(d, n, discordance) @ rejection)


def _precision():
    return {
        str(d): {str(n): _power(n, d) for n in (4, 50, 100, 200, 400, 800)}
        for d in (0.1, 0.2, 0.4, 0.6)
    }


def _fixture(slots, unit):
    # Artificial ligand coordinates, no deposit geometry, poses or RMSD.
    factor = 1 if unit == "nm" else 10

    def xyz(a):
        return (np.array(a) * factor).tolist()

    searches = []
    reference = []
    for i, search in enumerate(slots):
        scenario = i % 9
        status = {6: "preparation_failed", 7: "empty", 8: "engine_failed"}.get(
            scenario, "returned"
        )
        record = dict(search_id=search, status=status)
        ref = dict(**record, heavy_ids=None, poses=[])
        if status == "returned":
            coords = [[0, 0.3, 0], [0.3, 0, 0]]
            if scenario == 2:
                coords = coords[::-1]
            if scenario == 3:
                coords = [[0.9, 0, 0]]
            rms = [[2.5, 2.0], [1.0, 3.0], [1.0, 1.5], [1.0], [3.0, 4.0], [None, 2.0]][
                scenario
            ]
            record.update(
                heavy_ids=["O1", "C1"],
                elements=["O", "C"],
                unit=unit,
                box_center=xyz([0, 0, 0]),
                donors=None
                if scenario == 4
                else [
                    dict(
                        heavy_id="N",
                        hydrogen_id="H",
                        element="N",
                        xyz=xyz([[0, 0, 0], [0.1, 0, 0]]),
                    )
                ],
                poses=[],
            )
            ref["heavy_ids"] = record["heavy_ids"].copy()
            for rank, (point, value) in enumerate(zip(coords, rms, strict=True), 1):
                pose = dict(rank=rank, pose_id=f"control-{rank}")
                record["poses"].append(
                    dict(
                        **pose,
                        xyz=xyz(
                            [point, [0, 0.12, 0] if scenario != 3 else [1.0, 0, 0]]
                        ),
                    )
                )
                ref["poses"].append(dict(**pose, rmsd_angstrom=value))
        searches.append(record)
        reference.append(ref)
    return dict(slots=searches), dict(slots=reference[::-1])


def _save(file, data):
    with file.open("x") as f:
        json.dump(data, f, sort_keys=True, indent=2, allow_nan=False)
        f.write("\n")


def _exercise(registration, out):
    results = []
    slots = _slots(registration)
    for unit in ("nm", "angstrom"):
        dest = out / unit
        dest.mkdir()
        blind, ref = _fixture(slots, unit)
        search = dest / "synthetic-search.json"
        choices = dest / "synthetic-choices.json"
        outcomes = dest / "synthetic-outcomes.json"
        _save(search, blind)
        _save(choices, _select(registration, search))
        digest = _sha(choices)
        _save(outcomes, ref)
        results.append(_check(registration, search, choices, digest, outcomes))
    if results[0] != results[1]:
        raise ValueError("Unit-sensitive pose selections")
    return dict(registered=len(slots), synthetic_only=True, **results[0])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("starts", "registration", "out"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    a.out.mkdir()
    _save(
        a.out / "controls.json",
        dict(
            waters=_water(a.starts, a.out / "variants"),
            power=_precision(),
            simulated_panel=_exercise(a.registration, a.out),
        ),
    )
