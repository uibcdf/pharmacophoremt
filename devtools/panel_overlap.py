"""Exposure review for #214. Read only public receipts, templates and old controls.

All PDB and writer coordinates in this comparison are explicitly in angstrom.
This descriptive screen has no threshold and cannot change panel membership.
"""

import argparse
import gzip
import json
import math
from collections import Counter
from itertools import combinations
from pathlib import Path
from statistics import mean

import networkx as nx

from devtools.blind_admission import _read
from devtools.blind_redocking import _index, _sha, _slots

_SEARCH = "691bd4ce32780634ef6212916f7176b41cec8003583a7e249ae3507a1f4bac90"
_STATES = "3c2ec805492e4d48ff291313d066ca57066c3077479714097377b4365c9ff4d2"
_PAST = "7132c85c641b48a90eae4b4ae03ef7c84abe9a2e13d9d74f8b33a81f5c455028"


def _skeleton(graph, inventory):
    """Forget elements and bond orders after checking the heavy inventory."""
    if Counter(
        nx.get_node_attributes(graph, "element").values()
    ) != inventory or not nx.is_connected(graph):
        raise ValueError("Historical or CCD connectivity needs review")
    return nx.k_core(graph, k=2)


def _template(path, digest, inventory):
    from Bio.PDB.MMCIF2Dict import MMCIF2Dict

    if _sha(path) != digest:
        raise ValueError("Unregistered component")
    rows = MMCIF2Dict(str(path))
    graph = nx.Graph()
    for name, element in zip(
        rows["_chem_comp_atom.atom_id"],
        rows["_chem_comp_atom.type_symbol"],
        strict=True,
    ):
        if element != "H":
            graph.add_node(name, element=element.upper())
    for i, j in zip(
        rows["_chem_comp_bond.atom_id_1"],
        rows["_chem_comp_bond.atom_id_2"],
        strict=True,
    ):
        if i in graph and j in graph:
            graph.add_edge(i, j)
    return _skeleton(graph, inventory)


def _shell(donors, center):
    local = [(e, p) for e, p in donors if math.dist(p, center) <= 8.0]
    counts = Counter()
    for (a, p), (b, q) in combinations(local, 2):
        counts[("".join(sorted((a, b))), math.floor(math.dist(p, q)))] += 1
    return counts


def _control(path, digest, name, inventory):
    if _sha(path) != digest:
        raise ValueError("Changed historical input")
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt") as stream:
        lines = stream.readlines()
    graph = nx.Graph()
    points, donors = [], []
    for s in lines:
        if s[:6] not in ("ATOM  ", "HETATM") or s[16] not in " A":
            continue
        xyz = tuple(float(s[j : j + 8]) for j in (30, 38, 46))
        element = s[76:78].strip().upper()
        if s.startswith("HETATM") and s[17:20] == name and element != "H":
            graph.add_node(int(s[6:11]), element=element)
            points.append(xyz)
        if s.startswith("ATOM") and (
            (element == "N" and s[17:20] != "PRO")
            or s[12:16].strip() in {"OG", "OG1", "OH"}
        ):
            donors.append((element, xyz))
    for line in lines:
        if line.startswith("CONECT"):
            start, *others = map(int, line[6:31].split())
            graph.add_edges_from(
                (start, end) for end in others if start in graph and end in graph
            )
    center = list(map(mean, zip(*points, strict=True)))
    return _skeleton(graph, inventory), _shell(donors, center)


def _comparison(graph, shell, other, historical):
    union = sum((shell | historical).values()) if shell is not None else 0
    return dict(
        same_skeleton=bool(graph) and nx.is_isomorphic(graph, other),
        shared_cycle_sizes=sorted(
            {len(c) for c in nx.minimum_cycle_basis(graph)}
            & {len(c) for c in nx.minimum_cycle_basis(other)}
        ),
        common_pairs=sum((shell & historical).values()) if union else None,
        union_pairs=union or None,
    )


def _audit(binding, templates, slots, searches):
    base = binding / "devguide/validation/data/independent_panel_2026-12-31"
    past = _read(base / "overlap.json", _PAST)
    states = _read(base / "states.json", _STATES)
    rows = _index(_read(searches, _SEARCH), _slots(slots))
    old = {}
    for key, inventory in past["control_ligands"].items():
        code, name = key.split("/")
        source = past["controls"][code]
        old[key] = _control(binding / source["path"], source["sha256"], name, inventory)

    shells = {}
    for record, row in zip(_read(slots)["slots"], rows, strict=True):
        key = record["key"]
        shell = None
        if row["status"] == "returned":
            if row["unit"] != "angstrom":
                raise ValueError("Expected angstrom export")
            sites = {d["heavy_id"]: (d["element"], d["xyz"][0]) for d in row["donors"]}
            shell = _shell(sites.values(), row["box_center"])
        if shells.setdefault(key, shell) != shell:
            raise ValueError("Recheck receptor across seeds")

    result = {}
    for key, shell in shells.items():
        component = key.split("/")[-1]
        inventory = past["comparisons"][key]["heavy_elements"]
        graph = _template(
            templates / (component + ".cif"), states[key]["ccd_sha256"], inventory
        )
        result[key] = {
            name: _comparison(graph, shell, *control) for name, control in old.items()
        }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("bindingmt", "templates", "slots", "searches", "output"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    result = _audit(args.bindingmt, args.templates, args.slots, args.searches)
    with args.output.open("x") as out:
        print(json.dumps(result, indent=2, sort_keys=True), file=out)
