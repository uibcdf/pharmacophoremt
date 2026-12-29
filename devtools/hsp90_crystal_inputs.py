"""Prepare only the measured Hsp90 examples of PHMT #207, in angstroms."""

import gzip
import hashlib
import xml.etree.ElementTree as ET
from collections import Counter

import numpy as np
from rdkit import Chem

_INPUTS = {
    "0TM-lig.cif": "7b800c00518f1ae43f9ceaad709b777dee84cb6a586fc485b6ffee3914e02930",
    "2N6-lig.cif": "4a013b2aac6f720c4d28d89b3f20f6c95ffabc1f8c1b2d23ec46f983a64d9105",
    "42C-lig.cif": "d983d2c35b40d813702a3a5214bbe1941295cc0263eb24cb48202039899998e9",
    "4FCP-validation.xml.gz": "b38179786873db738059e1e655bfe7c028966463e457eeb36f53fa0551d584fd",
    "4FCP.ccp4": "ff10afff71b75afe86995279b69cc6c3f85a35b2b9a6a7414788cb2e8da05c2f",
    "4FCP.cif": "f5a247317efc51ab650494f9b12621ebc607301134b206692c4c457c752faf89",
    "4FCQ-validation.xml.gz": "49f648672ab168362b88e6e4216d3ffccb5cbbf8033383e2dc7ac4af8f70b682",
    "4FCQ.ccp4": "aba3faddf931b7e281029163cbd43ee03d2263543652a9db1b84017c7c851089",
    "4FCQ.cif": "aefa9e30558b4c36674658b0d601790a5ce60cb32cddc93bdfde807dd7a7064d",
    "4FCR-validation.xml.gz": "4da8349d8c029bde300830ac3e4c0951f084523bf68db7e408e61f4978b8ee7b",
    "4FCR.ccp4": "806cf158c05699fd4b9bd82d14886d0bfea33c442ddb591a70d17d269a036e2b",
    "4FCR.cif": "e3a1358c00f133becf367aefc41e2ac5dc562e435769a73825ea980c204cc0e9",
}
# CCD identifiers, corresponding ring atoms in 42C order, and proposed acceptor.
_SERIES = {
    "4FCP": ("42C", "C1 C2 C3 N4 C5 N6 N7 C8 N9", "N7"),
    "4FCQ": ("2N6", "C4 C8 C9 N3 C2 N1 C12 C11 N10", "N21"),
    "4FCR": ("0TM", "C7 C9 C10 N2 C8 N1 C12 C11 N3", "N4"),
}
_SITE = [48, 51, 52, 55, 93, 96, 97, 98, 107, 138, 184, 186]


def _check(ok, reason):
    if not ok:
        raise ValueError(reason)


def _graph(path, ligand, ring, tip):
    import gemmi

    doc = gemmi.cif.read(str(path)).sole_block()
    _check(
        doc.name == ligand
        and int(doc.find_value("_chem_comp.pdbx_formal_charge")) == 0,
        "Wrong CCD",
    )
    atoms = {
        k: e.title()
        for k, e in doc.find("_chem_comp_atom.", ["atom_id", "type_symbol"])
    }
    bonds = [
        list(row)
        for row in doc.find(
            "_chem_comp_bond.", ["atom_id_1", "atom_id_2", "value_order"]
        )
    ]
    neighbors = Counter()
    edges = []
    for a, b, t in bonds:
        if atoms[a] == "H" or atoms[b] == "H":
            neighbors[b if atoms[a] == "H" else a] += 1
        else:
            edges.append([a, b, t])
    ref = ring.split()
    mapped = sorted(
        sorted([ref.index(a), ref.index(b)])
        for a, b, t in edges
        if a in ref and b in ref
    )
    _check(
        mapped
        == [
            [0, 1],
            [0, 5],
            [1, 2],
            [1, 6],
            [2, 3],
            [2, 8],
            [3, 4],
            [4, 5],
            [6, 7],
            [7, 8],
        ],
        "Ring mismatch",
    )
    elements = {k: v for k, v in atoms.items() if v != "H"}
    _check(
        [elements[k] for k in ref]
        == list("CCCNCN" + ("N" if ligand == "42C" else "C") + "CN"),
        "Mapped elements",
    )
    if ligand == "42C":
        _check(neighbors["N7"] == 1 and neighbors["N9"] == 0, "7H reference changed")
        stem = None
    else:
        ((a, b),) = [(a, b) for a, b, t in edges if t == "TRIP"]
        stem = b if a == tip else a
        _check(
            tip in (a, b)
            and elements[tip] == "N"
            and elements[stem] == "C"
            and any({u, v} == {stem, ref[6]} for u, v, t in edges),
            "Wrong nitrile",
        )
    return dict(
        id=ligand,
        ring=ref,
        tip=tip,
        stem=stem,
        elements=elements,
        hydrogen_count=dict(neighbors),
        bonds=edges,
    )


def _molecule(graph, order, positions, control=None):
    """Use CCD hydrogen counts without assigning any experimental H positions."""
    mol = Chem.RWMol()
    ids = {}
    tip = graph["tip"]
    parent = graph["id"] == "42C"
    _check(
        control is None or control == ("9H" if parent else "ethynyl"), "Wrong control"
    )
    for name in order:
        element = graph["elements"][name]
        count = graph["hydrogen_count"].get(name, 0)
        if control == "9H" and name in ("N7", "N9"):
            count = int(name == "N9")
        if control == "ethynyl" and name == tip:
            element, count = "C", 1
        atom = Chem.Atom(element)
        atom.SetNoImplicit(True)
        atom.SetNumExplicitHs(count)
        ids[name] = mol.AddAtom(atom)
    types = {
        "SING": Chem.BondType.SINGLE,
        "DOUB": Chem.BondType.DOUBLE,
        "TRIP": Chem.BondType.TRIPLE,
    }
    for a, b, t in graph["bonds"]:
        if control == "9H" and "C8" in (a, b):
            t = "DOUB" if "N7" in (a, b) else "SING"
        mol.AddBond(ids[a], ids[b], types[t])
    m = mol.GetMol()
    Chem.SanitizeMol(m)
    _check(
        Chem.GetFormalCharge(m) == 0
        and not any(a.GetNumRadicalElectrons() for a in m.GetAtoms()),
        "Check graph",
    )
    conf = Chem.Conformer(len(order))
    for i, p in enumerate(positions):
        conf.SetAtomPosition(i, np.asarray(p).tolist())
    m.AddConformer(conf)
    return m


def _xyz(atom):
    return atom.pos.tolist()


def _map(path, st):
    import gemmi

    density = gemmi.read_ccp4_map(str(path))
    density.setup(float("nan"))
    grid = density.grid
    np.testing.assert_allclose(
        grid.unit_cell.parameters, st.cell.parameters, atol=0.0001, rtol=0
    )
    _check(grid.spacegroup.number == st.find_spacegroup().number, "Space group")
    grid.normalize()
    _check(np.isfinite(grid.array).all(), "Missing map data")
    return grid


def _site_data(grid, validation, chain, r, atom):
    info = validation[chain, r.name, r.seqid.num]
    return dict(
        id=r.seqid.num,
        atom=atom.name,
        serial=atom.serial,
        xyz=_xyz(atom),
        occupancy=round(atom.occ, 2),
        b=round(atom.b_iso, 2),
        map_sigma=round(grid.interpolate_value(atom.pos), 3),
        residue_rscc=float(info.get("rscc")),
        residue_rsr=float(info.get("rsr")),
    )


def _read_copy(chain, graph, grid, validation):
    (ligand,) = [r for r in chain if r.name == graph["id"]]
    protein = {r.seqid.num: r for r in chain if r.het_flag == "A"}
    flags = [r.seqid.num for r in chain if any(a.altloc != "\0" for a in r)]
    ca = {str(i): [r.name, *_xyz(r["CA"][0])] for i, r in protein.items() if "CA" in r}
    _check(not set(_SITE + [301]) & set(flags), "Ambiguous pocket")
    alternate_ca = {}
    for i in flags:
        pair = protein[i]["CA"]
        _check(
            [(a.altloc, a.occ) for a in pair] == [("A", 0.5), ("B", 0.5)],
            "Check Cα occupancies",
        )
        alternate_ca[str(i)] = _xyz(pair[1])
    order = [a.name for a in ligand]
    _check(
        dict(zip(order, (a.element.name for a in ligand), strict=True))
        == graph["elements"]
        and len(set(order)) == len(order),
        "Check ligand axis",
    )
    _check(all(a.occ == 1 for a in ligand), "Partial ligand")
    contact = {}
    for i, atom in [
        (51, "ND2"),
        (51, "OD1"),
        (51, "CG"),
        (93, "OD1"),
        (93, "OD2"),
        (97, "N"),
    ]:
        r = protein[i]
        contact[f"{i}.{atom}"] = _site_data(grid, validation, chain.name, r, r[atom][0])
    waters = {}
    for r in chain:
        if r.name == "HOH":
            _check(len(r) == 1 and r[0].element.name == "O", "Unknown water model")
            waters[str(r.seqid.num)] = _site_data(grid, validation, chain.name, r, r[0])
    _check(len(waters) == sum(r.name == "HOH" for r in chain), "Water key collision")
    nearby = [
        i
        for i, r in protein.items()
        if any(a.pos.dist(b.pos) <= 5 for a in r for b in ligand)
    ]
    info = validation[chain.name, ligand.name, ligand.seqid.num]
    tip = _site_data(grid, validation, chain.name, ligand, ligand[graph["tip"]][0])
    return dict(
        ca=ca,
        alternate_ca=alternate_ca,
        nearby=nearby,
        protein=contact,
        waters=waters,
        order=order,
        ligand=[_xyz(a) for a in ligand],
        tip=tip,
        ligand_flags=dict(Counter(e.tag for e in info)),
        geometry_flag=info.get("ligand_geometry_outlier"),
    )


def _prepare(root):
    import gemmi

    for name, digest in _INPUTS.items():
        _check(
            hashlib.sha256((root / name).read_bytes()).hexdigest() == digest,
            "Input changed " + name,
        )
    entries = {}
    copies = {}
    graphs = {}
    for code, (lig, ring, tip) in _SERIES.items():
        graph = _graph(root / f"{lig}-lig.cif", lig, ring, tip)
        graphs[code] = graph
        block = gemmi.cif.read(str(root / (code + ".cif"))).sole_block()
        st = gemmi.make_structure_from_block(block)
        st.merge_chain_parts()
        _check(
            len(st) == 1
            and block.find_value("_struct_ref.pdbx_db_accession") == "P07900",
            "Different protein",
        )
        _check(
            all(a.element.name != "H" for c in st[0] for r in c for a in r),
            "Review observed H",
        )
        grid = _map(root / (code + ".ccp4"), st)
        with gzip.open(root / (code + "-validation.xml.gz")) as f:
            doc = ET.parse(f)
        validation = {
            (q.get("chain"), q.get("resname"), int(q.get("resnum"))): q
            for q in doc.findall("ModelledSubgroup")
            if q.get("model") == "1"
        }
        sequence = "".join(
            gemmi.cif.as_string(
                block.find_value("_entity_poly.pdbx_seq_one_letter_code_can")
            ).split()
        )
        entries[code] = dict(
            sequence=sequence,
            spacegroup=st.spacegroup_hm,
            resolution=st.resolution,
            rfree=float(block.find_value("_refine.ls_R_factor_R_free")),
            ph=float(block.find_value("_exptl_crystal_grow.pH")),
            temperature=float(block.find_value("_diffrn.ambient_temp")),
            map_shape=list(grid.shape),
        )
        for chain in st[0]:
            copies[code + chain.name] = _read_copy(chain, graph, grid, validation)
    _check(
        list(copies) == ["4FCPA", "4FCPB", "4FCQA", "4FCRA"], "Check asymmetric units"
    )
    _check(
        len({d["sequence"] for d in entries.values()}) == 1 and len(sequence) == 236,
        "Sequence mismatch",
    )
    _check(
        sorted(set(copies["4FCPA"]["nearby"]) & set(copies["4FCPB"]["nearby"]))
        == _SITE,
        "Parent fit changed",
    )
    return dict(
        entries=entries,
        copies=copies,
        graphs=graphs,
        inputs=_INPUTS,
        local_ca=_SITE,
        length_unit="angstrom",
        angle_unit="degree",
    )
