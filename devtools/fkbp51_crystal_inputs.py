"""Recover the four FKBP51 ligand graphs and the observed pockets of PHMT #209."""

import gzip
import hashlib
import xml.etree.ElementTree as ET
from collections import Counter

import numpy as np
from scipy.spatial.distance import cdist

from devtools.hsp90_crystal_inputs import _check, _map, _site_data, _xyz

_INPUTS = {
    "7APQ-validation.xml.gz": "61e69d93018cb35095d386f6327b8ff8cc940333c8d39ca1b205a4db54a2bab7",
    "7APQ.ccp4": "c5aa15f92331003369ae238fd22705b231d307bc70e56177dd6a0476b2946484",
    "7APQ.cif": "3b411e35a8e40519e07512a3ff8da60ae261f1c8fd994805018a25b81c52a410",
    "7APS-validation.xml.gz": "9bc7c6479b90ce1c652bd2e7aab713c288a500e4ffaf90d490dcc327f4065339",
    "7APS.ccp4": "0a9c7b760607965ac07276d2579fb882051a074973bdb6a9782db3ae676afa5b",
    "7APS.cif": "52c6ace176e6ddb86b0697ba1a12cf5379ddc52d40a60310b099b866b9f84c4d",
    "7APT-validation.xml.gz": "ac13e374dbc9cc011945da390c447cead9bfee9a1e20238e445ffcd043fb1988",
    "7APT.ccp4": "1437f7ec228e3101c1817b8e6b5167f6ac3b680e8c4b9c22d9e0a9ecf9c692f1",
    "7APT.cif": "2c3112f28fba620817e9f7ba0c04afe30238567601936708ee299d56c2b010bb",
    "7APW-validation.xml.gz": "ed34598be395bc79cec4387c4f5f59efc7ddb6513d70a71593c9013a129f4ccb",
    "7APW.ccp4": "1eab378cf980d47c5e0840106988081e6b6f919a26f4eb3c48c6c615f5de4ece",
    "7APW.cif": "62e3320900ed52746d31f5fde31ce5fec5a0fc8e809b9b0c0155bd05f481655b",
    "RQW-lig.cif": "4caadb5f8ffc64d7ca9bb2dc8c0036f4fcaed6327706b0dd413e51d91e41b9c5",
    "RR5-lig.cif": "b15a9336ef6ecfd5064606d949522bccd27bac76e2c97a44a3a720a2be8fb353",
    "RRZ-lig.cif": "696b029c4be513bcd5be2597922c2199ef9a7d3fc01da3c893f54d9bc77d1237",
    "RSB-lig.cif": "fd0e6bfaf17105293d99104070d47bf3fe9bf5c813318fc506fa91208b7607ba",
}

# Corresponding names, one representative of each symmetry-equivalent
# peripheral choice. The first ten positions define the bicycle.
_NAMES = {
    "7APT": "C3 C4 N1 C7 C8 N2 C12 C11 C10 C9 C5 O3 C1 C2 C6 O1 O2 S1 O4 O5 C13 C14 C15 C16 C17 C18 CL1 CL2",
    "7APS": "CAH CAN NAM C CA N CAC CAB CAA CB CAP O CBC CBB CAQ OBA OAZ SAI OAJ OAK CAL CAV CAU CAT CAS CAR CL2 CL1 CAY",
    "7APQ": "C3 C4 N1 C11 C12 N3 C16 C15 C14 C13 C5 O2 C1 O1 C2 C6 C7 C8 C9 C10 N2 S1 O3 O4 C17 C18 C19 C20 C21 C22 C23 N4 S2",
    "7APW": "CAQ CAR NAS C CA N CAN CAO CAL CB CAZ O CBH OAV CAU CBB CBG CBF CBE CBD NBC SAG OAH OAI CAB CAA CAF CAE CAX CAD CAC NAY SAW CBA",
}
_CCD = {"7APT": "RRZ", "7APS": "RR5", "7APQ": "RQW", "7APW": "RSB"}
_PARENTS = {"7APT": ("A440", "A317"), "7APQ": ("A372", "A313")}
_SITE = [57, 67, 68, 77, 85, 86, 87, 90, 113, 118, 121, 122, 128, 130]


def _graph(root, code):
    import gemmi

    label = _CCD[code]
    b = gemmi.cif.read(str(root / (label + "-lig.cif"))).sole_block()
    _check(
        b.name == label and int(b.find_value("_chem_comp.pdbx_formal_charge")) == 0,
        "CCD identity",
    )
    columns = [
        "atom_id",
        "type_symbol",
        "pdbx_stereo_config",
        *[f"pdbx_model_Cartn_{i}_ideal" for i in "xyz"],
    ]
    heavy = {}
    ideal = {}
    stereo = {}
    for name, element, config, *p in b.find("_chem_comp_atom.", columns):
        if element == "H":
            continue
        heavy[name] = element.title()
        ideal[name] = list(map(float, p))
        if config in ("R", "S"):
            stereo[name] = config
    edges = []
    hydrogens = Counter()
    names = _NAMES[code].split()
    _check(len(names) == len(set(names)) and set(names) == heavy.keys(), "Atom mapping")
    for a, z, t in b.find(
        "_chem_comp_bond.", ["atom_id_1", "atom_id_2", "value_order"]
    ):
        if a in heavy and z in heavy:
            edges.append([a, z, t])
        else:
            hydrogens[z if a not in heavy else a] += 1
    methyl = None if code in _PARENTS else names[-1]
    alpha = names[10]
    _check(hydrogens[alpha] == (1 if methyl else 2), "Alpha center")
    if methyl:
        _check(
            hydrogens[methyl] == 3
            and any({a, z} == {alpha, methyl} and t == "SING" for a, z, t in edges),
            "Attachment",
        )
    ordered = {}
    for center in stereo:
        ordered[center] = sorted(
            [z if a == center else a for a, z, t in edges if center in (a, z)],
            key=names.index,
        )
    _check(
        set(stereo) == ({names[i] for i in (0, 4, 6)} | ({alpha} if methyl else set())),
        "Stereo mapping",
    )
    return dict(
        id=label,
        names=names,
        elements=heavy,
        bonds=edges,
        hydrogen_count=dict(hydrogens),
        stereo=stereo,
        neighbors=ordered,
        ideal_signs=_signs(ordered, ideal),
        alpha=alpha,
        tip=methyl or alpha,
        methyl=methyl,
        carbonyl=names[11],
    )


def _signs(neighbors, xyz):
    result = {}
    for k, ids in neighbors.items():
        det = np.linalg.det([np.subtract(xyz[i], xyz[k]) for i in ids])
        _check(abs(det) > 0.1, "Degenerate ligand center")
        result[k] = int(np.sign(det))
    return result


def _changes(p, m):
    # Align CCD bond orders directly, before RDKit aromaticity perception.
    a, b = p["names"], m["names"]
    _check(
        [p["elements"][k] for k in a] == [m["elements"][k] for k in b[:-1]],
        "Element mapping",
    )

    def edges(g):
        names = g["names"]
        return {
            tuple(sorted([names.index(i), names.index(j)])): t
            for i, j, t in g["bonds"]
            if g["methyl"] not in (i, j)
        }

    old, new = edges(p), edges(m)
    _check(old.keys() == new.keys(), "Unexpected connectivity")
    for i in (0, 4, 6):
        _check(
            [a.index(k) for k in p["neighbors"][a[i]]]
            == [b.index(k) for k in m["neighbors"][b[i]]]
            and p["ideal_signs"][a[i]] == m["ideal_signs"][b[i]],
            "Core stereochemistry",
        )
    return [
        [a[i], a[j], old[i, j], b[i], b[j], new[i, j]]
        for i, j in sorted(old)
        if old[i, j] != new[i, j]
    ]


def _alt(a):
    return a.altloc.strip("\0")


def _pocket(st, c, lig, alt, graph, grid, xml):
    # Individual alternatives only. No ligand coordinates are averaged.
    atoms = {a.name: a for a in lig if not a.is_hydrogen() and _alt(a) == alt}
    _check(
        {k: a.element.name for k, a in atoms.items()} == graph["elements"],
        "Observed elements",
    )
    xyz = {k: _xyz(a) for k, a in atoms.items()}
    signs = _signs(graph["neighbors"], xyz)
    (occ,) = set(round(a.occ, 2) for a in atoms.values())
    v = xml[c.name, lig.name, lig.seqid.num, alt]
    ends = {}
    for k in {graph["tip"], graph["alpha"], graph["carbonyl"]}:
        ends[k] = _site_data(
            grid, {(c.name, lig.name, lig.seqid.num): v}, c.name, lig, atoms[k]
        )
    ca, backbone = {}, {}
    points = []
    for r in c:
        if r.het_flag != "A":
            continue
        i = str(r.seqid.num)
        ca[i] = dict(
            name=r.name,
            positions={_alt(a): _xyz(a) for a in r["CA"]},
            occupancy={_alt(a): round(a.occ, 2) for a in r["CA"]},
        )
        for a in r:
            if not a.occ or a.is_hydrogen():
                continue
            if _alt(a) in ("", "A"):
                points.append((int(i), _xyz(a)))
            if (
                (i in ("83", "84", "85") and a.name == "N")
                or (i == "85" and a.name == "O")
                or (i == "91" and a.name in ("OD1", "OD2"))
            ):
                backbone.setdefault(i + "." + a.name, {})[_alt(a)] = _xyz(a)
    indices, protein = zip(*points)
    nearby = sorted(
        set(
            np.array(indices)[
                cdist(protein, list(xyz.values())).min(axis=1) <= 5
            ].tolist()
        )
    )
    origin = atoms[graph["alpha"]].pos
    waters = {}
    for ch in st[0]:
        for r in ch:
            if r.name != "HOH":
                continue
            for a in r:
                if a.element.name != "O":
                    continue
                suffix = _alt(a)
                key = ch.name + str(r.seqid.num) + suffix
                for op in range(1 + len(st.cell.images)):
                    image = st.cell.find_nearest_pbc_position(origin, a.pos, op)
                    if origin.dist(image) > 14:
                        continue
                    mate = key if image.dist(a.pos) < 1e-5 else f"{key}@{op}"
                    _check(mate not in waters, "Ambiguous oxygen")
                    info = xml[ch.name, r.name, r.seqid.num, suffix]
                    water = _site_data(
                        grid, {(ch.name, r.name, r.seqid.num): info}, ch.name, r, a
                    )
                    water.update(source=key, xyz=np.round(image.tolist(), 9).tolist())
                    waters[mate] = water
    # Record crystal contacts to the target atom (parent water or methyl).
    center = atoms[graph["tip"]].pos
    if not graph["methyl"]:
        center = type(center)(*waters[_PARENTS[st.name.upper()][0]]["xyz"])
    contacts = []
    for ch in st[0]:
        for r in ch:
            for a in r:
                if not a.occ or a.is_hydrogen():
                    continue
                image = st.cell.find_nearest_image(center, a.pos)
                d = image.dist()
                if not 1e-5 < d <= 4.8:
                    continue
                contacts.append(
                    [
                        round(d, 6),
                        ch.name,
                        r.name,
                        r.seqid.num,
                        a.name,
                        _alt(a),
                        image.symmetry_code(),
                    ]
                )
    return dict(
        chain=c.name,
        ligand_id=lig.seqid.num,
        alt=alt,
        occupancy=occ,
        ligand=xyz,
        ca=ca,
        partners=backbone,
        nearby=nearby,
        waters=waters,
        signs=signs,
        atoms=ends,
        flags=dict(Counter(x.tag for x in v)),
        contacts=sorted(contacts),
        explicit_h=sum(a.is_hydrogen() for a in lig if _alt(a) == alt),
    )


def _prepare(root):
    import gemmi

    for f, digest in _INPUTS.items():
        _check(
            hashlib.sha256((root / f).read_bytes()).hexdigest() == digest,
            "Input changed " + f,
        )
    graphs = {c: _graph(root, c) for c in _CCD}
    changes = {
        m: _changes(graphs[p], graphs[m])
        for p, m in (("7APT", "7APS"), ("7APQ", "7APW"))
    }
    copies, entries = {}, {}
    for code, g in graphs.items():
        b = gemmi.cif.read(str(root / (code + ".cif"))).sole_block()
        st = gemmi.make_structure_from_block(b)
        st.merge_chain_parts()
        _check(
            len(st) == 1
            and st.name.upper() == code
            and b.find_value("_struct_ref.pdbx_db_accession") == "Q13451",
            "Crystal",
        )
        grid = _map(root / (code + ".ccp4"), st)
        with gzip.open(root / (code + "-validation.xml.gz")) as f:
            xml = {
                (
                    q.get("chain"),
                    q.get("resname"),
                    int(q.get("resnum")),
                    q.get("altcode").strip(),
                ): q
                for q in ET.parse(f).findall("ModelledSubgroup")
                if q.get("model") == "1"
            }
        entries[code] = dict(
            spacegroup=st.spacegroup_hm,
            cell=list(st.cell.parameters),
            resolution=st.resolution,
            rfree=float(b.find_value("_refine.ls_R_factor_R_free")),
            ph=float(b.find_value("_exptl_crystal_grow.pH")),
            temperature=float(b.find_value("_diffrn.ambient_temp")),
            map_shape=list(grid.shape),
            n_water_positions=sum(
                a.element.name == "O"
                for c in st[0]
                for r in c
                if r.name == "HOH"
                for a in r
            ),
        )
        for c in st[0]:
            (lig,) = [r for r in c if r.name == g["id"]]
            for alt in sorted({_alt(a) for a in lig if not a.is_hydrogen()}):
                key = code + c.name + alt
                copies[key] = _pocket(st, c, lig, alt, g, grid, xml)
    _check(
        list(copies) == ["7APTA", "7APSA", "7APSB", "7APQAA", "7APQAB", "7APWA"],
        "Pocket assignment",
    )
    _check(
        sorted(
            set.intersection(
                *(set(c["nearby"]) for k, c in copies.items() if k[:4] in _PARENTS)
            )
        )
        == _SITE,
        "Parent site",
    )
    return dict(
        inputs=_INPUTS,
        graphs=graphs,
        copies=copies,
        entries=entries,
        changes=changes,
        local_ca=_SITE,
        length_unit="angstrom",
    )
