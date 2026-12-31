"""Audit and optionally extract the six FKBP51 starting coordinate inventories.

Use only the chosen ligand alternative. Keep the other alternatives flagged
for review. Coordinate-only CIF files are unsuitable as simulation inputs.
"""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

_EVIDENCE = (
    Path(__file__).resolve().parents[1]
    / "devguide/evidence/fkbp51_methyl_water_20261229.json"
)
_CHOICES = {
    "7APQAA": ("A372", "A313"),
    "7APQAB": ("A372", "A313"),
    "7APWA": ("A541", "A343"),
}


def _distance(a, b):
    return round(float(np.linalg.norm(np.subtract(a, b))), 6)


def _audit(copy, graph, site, control, *, depleted):
    wet = copy["waters"]
    waters = {k: v["xyz"] for k, v in wet.items() if not (depleted and k == site)}
    control_contacts = {}
    for residue in ("83", "84", "85", "91"):
        contact = min(
            _distance(waters[control], positions[""])
            for key, positions in copy["partners"].items()
            if key.split(".")[0] == residue and key != "85.O"
        )
        control_contacts[residue] = contact
    if max(control_contacts.values()) > 3.5:
        raise ValueError("Control has lost a partner")
    oxygen = copy["partners"]["85.O"][""]
    adjacent = {
        k: _distance(x, oxygen)
        for k, x in waters.items()
        if _distance(x, oxygen) <= 3.5
    }
    if adjacent != copy["gln85"]["A"]:
        raise ValueError("Changed Gln85 neighborhood")
    distances = {
        k: _distance(x, waters[site])
        for k, x in waters.items()
        if k in adjacent and site in waters and k != site
    }
    nearest = min(
        (_distance(x, w), name, key)
        for name, x in copy["ligand"].items()
        if graph["elements"][name] == "C"
        for key, w in waters.items()
    )
    return dict(
        nearest_carbon_water=list(nearest),
        short_contact=nearest[0] <= 3.0,
        control_distances_A=control_contacts,
        site_present=site in waters,
        gln85_distances_A=adjacent,
        site_to_second_A=distances,
        path_via=sorted(k for k, v in distances.items() if v <= 3.5),
    )


def _extract(source, out, name, copy, graph, site, control, depleted):
    import gemmi

    table = (
        gemmi.cif.read_file(str(source)).sole_block().find_mmcif_category("_atom_site.")
    )
    tags = [tag.split(".")[1] for tag in table.tags]
    doc = gemmi.cif.Document()
    dest = doc.add_new_block(name).init_loop("_atom_site.", tags)
    for row in table:
        values = list(row)
        atom = dict(zip(tags, values, strict=True))
        if atom["auth_comp_id"] == graph["id"] and atom["label_alt_id"] != (
            copy["alt"] or "."
        ):
            continue
        if (
            depleted
            and atom["auth_comp_id"] == "HOH"
            and atom["auth_asym_id"] + atom["auth_seq_id"] == site
        ):
            continue
        dest.add_row(values)
    path = out / (name + ("-depleted" if depleted else "-wet") + ".cif")
    doc.write_file(str(path))
    st = gemmi.read_structure(str(path))
    (chain,) = st[0]
    (ligand,) = [r for r in chain if r.name == graph["id"]]
    observed = {a.name: a.pos.tolist() for a in ligand if not a.is_hydrogen()}
    if observed != copy["ligand"] or len(ligand) != len(observed) + copy["explicit_h"]:
        raise ValueError("Changed ligand coordinates")
    waters = {
        chain.name + str(r.seqid.num): r["O"][0].pos.tolist()
        for r in chain
        if r.name == "HOH"
    }
    for key in [control, *copy["gln85"]["A"]] + ([] if depleted else [site]):
        if waters[key] != copy["waters"][key]["xyz"]:
            raise ValueError("Changed water identity")
    if (site in waters) == depleted:
        raise ValueError("Depletion failed")
    alternates = {
        r.seqid.num
        for r in chain
        if r.het_flag == "A" and any(a.has_altloc() for a in r)
    }
    return dict(
        waters=len(waters),
        unresolved_protein_positions=len(alternates),
        atoms=st[0].count_atom_sites(),
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
    )


def _run(inputs=None, out=None):
    baseline = json.loads(_EVIDENCE.read_text())
    result = {}
    for name, (site, control) in _CHOICES.items():
        copy = baseline["copies"][name]
        graph = baseline["graphs"][name[:4]]
        candidate = dict(
            site=site,
            control=control,
            ligand=graph["id"],
            occupancy=copy["occupancy"],
            supplied_h=copy["explicit_h"],
            ccd_h=sum(graph["hydrogen_count"].values()),
        )
        for key in ("wet", "depleted"):
            data = _audit(copy, graph, site, control, depleted=key == "depleted")
            if inputs is not None:
                src = inputs / (name[:4] + ".cif")
                if (
                    hashlib.sha256(src.read_bytes()).hexdigest()
                    != baseline["inputs"][src.name]
                ):
                    raise ValueError("Changed crystal")
                data["inventory"] = _extract(
                    src, out, name, copy, graph, site, control, key == "depleted"
                )
            candidate[key] = data
        result[name] = candidate
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    args.output.mkdir()
    print(json.dumps(_run(args.inputs, args.output), indent=2, sort_keys=True))
