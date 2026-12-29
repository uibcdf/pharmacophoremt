"""Read only the two deposited Con A examples of PHMT #208. Lengths in Å."""

import gzip
import hashlib
import xml.etree.ElementTree as ET
from collections import Counter

import numpy as np
from rdkit import Chem
from scipy.spatial.distance import cdist

from devtools.hsp90_crystal_inputs import _check, _map, _site_data, _xyz

_INPUTS = {
    "1CVN-validation.xml.gz": "a19cd3dccb4d0ad78288ef7cc35f113aed29abb6f3e8e0f9b354b13973a8782a",
    "1CVN.ccp4": "7f0af8ac1689133a081dd7d87708d7657f5c2cb5d772d702f742d4cd17f3772b",
    "1CVN.cif": "7d1dffbda5499945eb0cbf2589b5a7bf208d9a1709540223eb19da4b98c28ee8",
    "3D4K-validation.xml.gz": "29899694136b7f8124173842bbabdf5899225fd257ddecdd8a70d8d23945a8a3",
    "3D4K.ccp4": "e217262770576746f4f22f482a97ac5daf5cf99465470d07d23d066f979d57d9",
    "3D4K.cif": "298c99745be38f25813a9d4c16927e0463614bbd216a828f0f507f0d947de255",
    "H1M-lig.cif": "b296632dd8e6efa838cfdf0a6215d933683d3973e10139083dfe2b07852d2258",
    "MAN-lig.cif": "79bc85094a794dfccdb827470fed9124e2dcaac2266d366d120d242d3d7aa8d5",
}
_SITE = [12, 13, 14, 15, 16, 97, 98, 99, 100, 207, 208, 226, 227, 228]
_LINKS = [("1.O3", "2.C1"), ("1.O6", "3.C1")]
_RING = [f"{i}.{a}" for i in (1, 2, 3) for a in ("C1", "C2", "C3", "C4", "C5", "O5")]


def _sugar(root, components):
    import gemmi

    elements, ideal, edges = {}, {}, []
    for i, code in enumerate(components, 1):
        block = gemmi.cif.read(str(root / f"{code}-lig.cif")).sole_block()
        _check(
            block.name == code
            and int(block.find_value("_chem_comp.pdbx_formal_charge")) == 0,
            "CCD",
        )
        tags = [
            "atom_id",
            "type_symbol",
            *[f"pdbx_model_Cartn_{a}_ideal" for a in "xyz"],
        ]
        for k, e, *xyz in block.find("_chem_comp_atom.", tags):
            if e == "H":
                continue
            ideal[f"{i}.{k}"] = np.array(xyz, float)
            # The terminal residues lose O1 at the glycosidic links.
            if i == 1 or k != "O1":
                elements[f"{i}.{k}"] = e
        for a, b, t in block.find(
            "_chem_comp_bond.", ["atom_id_1", "atom_id_2", "value_order"]
        ):
            pair = [f"{i}.{a}", f"{i}.{b}"]
            if set(pair) <= elements.keys():
                _check(t == "SING", "Unexpected sugar bond order")
                edges.append(pair)
    tip = "1.O2" if components[0] == "MAN" else "1.O8"
    arm = ["1.C2", tip] if tip == "1.O2" else ["1.C2", "1.C7", "1.C8", tip]
    paths = [arm] + ([["1.C1", "1.O1", "1.C9"]] if tip == "1.O8" else [])
    for path in paths:
        for a, b in zip(path, path[1:]):
            _check(any(set(edge) == {a, b} for edge in edges), "Missing substituent")
    edges.extend(map(list, _LINKS))
    neighbors = {}
    signs = {}
    for i in (1, 2, 3):
        for j in range(1, 6):
            center = f"{i}.C{j}"
            near = sorted(b if a == center else a for a, b in edges if center in (a, b))
            _check(len(near) == 3, "Expected three heavy neighbors")
            neighbors[center] = near
            # For a terminal C1 the bridging O takes the departing O1 position.
            names = [k if k[0] == str(i) else f"{i}.O1" for k in near]
            signs[center] = int(
                np.sign(np.linalg.det([ideal[k] - ideal[center] for k in names]))
            )
    return dict(
        components=components,
        tip=tip,
        arm=arm,
        elements=elements,
        edges=edges,
        neighbors=neighbors,
        ideal_sign=signs,
    )


def _handedness(graph, xyz):
    signed = {
        k: float(np.linalg.det([np.subtract(xyz[a], xyz[k]) for a in names]))
        for k, names in graph["neighbors"].items()
    }
    _check(
        all(x * graph["ideal_sign"][k] > 0 for k, x in signed.items()),
        "Sugar stereochemistry",
    )
    return {k: round(d, 5) for k, d in signed.items()}


def _molecule(graph, xyz, *, carbon=False):
    """Neutral graph, implicit H. Optionally disable only the queried OH."""
    edit = Chem.RWMol()
    ids = {
        k: edit.AddAtom(Chem.Atom("C" if carbon and k == graph["tip"] else e))
        for k, e in sorted(graph["elements"].items())
    }
    for a, b in graph["edges"]:
        edit.AddBond(ids[a], ids[b], Chem.BondType.SINGLE)
    mol = edit.GetMol()
    Chem.SanitizeMol(mol)
    conf = Chem.Conformer(len(ids))
    for k, i in ids.items():
        conf.SetAtomPosition(i, np.asarray(xyz[k]).tolist())
    mol.AddConformer(conf)
    Chem.AssignStereochemistryFrom3D(mol)
    idx = ids[graph["tip"]]
    _check(
        mol.GetAtomWithIdx(idx).GetTotalNumHs() == (3 if carbon else 1),
        "Terminal group",
    )
    return mol, idx


def _copy(st, chain, ligand, graph, grid, validation):
    c = chain.name
    links = {
        frozenset(
            (p.chain_name, f"{p.res_id.seqid.num}.{p.atom_name}")
            for p in (link.partner1, link.partner2)
        )
        for link in st.connections
        if link.type.name == "Covale" and link.partner1.chain_name == ligand.name
    }
    _check(
        links == {frozenset((ligand.name, a) for a in pair) for pair in _LINKS},
        "Glycosidic bonds",
    )
    _check([r.name for r in ligand] == graph["components"], "Sugar components")
    atoms = {f"{r.seqid.num}.{a.name}": a for r in ligand for a in r}
    _check(
        {k: a.element.name for k, a in atoms.items()} == graph["elements"], "Sugar axis"
    )
    xyz = {k: _xyz(a) for k, a in atoms.items()}
    omitted = [k for k, a in atoms.items() if not a.occ]
    _check(not set(omitted) & set(_RING + [graph["tip"]]), "Unobserved sugar anchor")
    protein = {r.seqid.num: r for r in chain if r.het_flag == "A"}
    ca = {
        str(i): [r.name, *_xyz(r["CA"][0])]
        for i, r in protein.items()
        if r["CA"][0].occ
    }
    site = dict()
    for k in ("14.ND2", "14.OD1", "16.OD1", "16.OD2", "228.NH1", "228.NH2", "228.CZ"):
        i, name = k.split(".")
        r = protein[int(i)]
        site[k] = _site_data(grid, validation, c, r, r[name][0])
        _check(site[k]["occupancy"] == 1, "Unobserved partner")
    # Include every observed sugar heavy atom, even on the outer branches.
    indices, points = zip(
        *[(i, _xyz(a)) for i, r in protein.items() for a in r if a.occ]
    )
    close = (
        cdist(points, [p for k, p in xyz.items() if k not in omitted]).min(axis=1) <= 5
    )
    nearby = sorted(set(np.array(indices)[close].tolist()))
    metals = {}
    for r in chain:
        if r.name not in ("CA", "MN"):
            continue
        metal = r[0]
        shell = {
            f"{u.seqid.num}.{a.name}": round(a.pos.dist(metal.pos), 4)
            for u in chain
            if u != r
            for a in u
            if a.occ and a.pos.dist(metal.pos) <= 2.8
        }
        metals[r.name] = dict(_site_data(grid, validation, c, r, metal), shell=shell)
    _check(
        len(metals["CA"]["shell"]) == 7
        and "14.OD1" in metals["CA"]["shell"]
        and len(metals["MN"]["shell"]) == 6,
        "Metal environment",
    )
    flags = {
        str(r.seqid.num): dict(
            Counter(x.tag for x in validation[ligand.name, r.name, r.seqid.num])
        )
        for r in ligand
    }
    tip = _site_data(grid, validation, ligand.name, ligand[0], atoms[graph["tip"]])
    return dict(
        ca=ca,
        nearby=nearby,
        protein=site,
        metals=metals,
        chain=ligand.name,
        ligand=xyz,
        zero_occupancy=omitted,
        flags=flags,
        tip=tip,
        triple_products=_handedness(graph, xyz),
    )


def _prepare(root):
    import gemmi

    for name, digest in _INPUTS.items():
        _check(
            hashlib.sha256((root / name).read_bytes()).hexdigest() == digest,
            "Input changed " + name,
        )
    entries, copies, graphs = {}, {}, {}
    for code, center in (("1CVN", "MAN"), ("3D4K", "H1M")):
        graph = graphs[code] = _sugar(root, [center, "MAN", "MAN"])
        block = gemmi.cif.read(str(root / (code + ".cif"))).sole_block()
        st = gemmi.make_structure_from_block(block)
        st.merge_chain_parts()
        _check(
            len(st) == 1
            and set(block.find_values("_struct_ref.pdbx_db_accession")) == {"P02866"},
            "Con A model",
        )
        chains = st[0]
        _check("".join(c.name for c in chains) == "ABCDEFGH", "Chain mapping")
        atoms = [a for c in chains for r in c for a in r]
        _check(
            all(
                a.altloc == "\0" and not a.is_hydrogen() and a.occ in (0, 1)
                for a in atoms
            ),
            "Check atom states",
        )
        grid = _map(root / (code + ".ccp4"), st)
        with gzip.open(root / (code + "-validation.xml.gz")) as f:
            doc = ET.parse(f)
        validation = {
            (q.get("chain"), q.get("resname"), int(q.get("resnum"))): q
            for q in doc.findall("ModelledSubgroup")
            if q.get("model") == "1"
        }
        waters = {}
        for c in chains:
            for r in c:
                if r.name != "HOH":
                    continue
                key = c.name + str(r.seqid.num)
                _check(
                    key not in waters
                    and len(r) == 1
                    and r[0].element.name == "O"
                    and r[0].occ == 1,
                    "Water assignment",
                )
                waters[key] = _site_data(grid, validation, c.name, r, r[0])
        entries[code] = dict(
            waters=waters,
            zero_occupancy=sum(a.occ == 0 for a in atoms),
            spacegroup=st.spacegroup_hm,
            cell=list(st.cell.parameters),
            resolution=st.resolution,
            rfree=float(block.find_value("_refine.ls_R_factor_R_free")),
            ph=float(block.find_value("_exptl_crystal_grow.pH")),
            temperature=float(block.find_value("_diffrn.ambient_temp")),
            map_shape=list(grid.shape),
        )
        for c, sugar in zip("ABCD", "EFGH", strict=True):
            ref = chains[c]["14"][0]["ND2"][0]
            _check(
                min("EFGH", key=lambda x: ref.pos.dist(chains[x][0]["C2"][0].pos))
                == sugar,
                "Different pocket",
            )
            copies[code + c] = _copy(
                st, chains[c], chains[sugar], graph, grid, validation
            )
    _check(
        sorted(set.intersection(*(set(copies["1CVN" + k]["nearby"]) for k in "ABCD")))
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
    )
