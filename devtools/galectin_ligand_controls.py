"""Ligand-only Gal3 inputs for PHMT #206. All local coordinate arrays use nm."""

from itertools import product

import molsysmt as msm
import numpy as np
from molsysmt.native import Structures
from rdkit import Chem
from rdkit.Chem import AllChem

from devtools.galectin_water_paths import _nm, _require
from pharmacophoremt import pyunitwizard as puw

# Remove H21x (parent 43). Parent 44 remains at position 43.
_CORE = np.delete(np.arange(2230, 2275), 43)
_PIVOT = [1, 2, 19]  # C2x, C3x, O8x
_ALPHA, _BETA, _TIP = 44, 45, 46
_ARMS = ("methyl", "amide", "isobutyl")


def _fit(ref, mobile):
    """Move the ligand-only template by the attachment triad, keeping O8x fixed."""
    xyz = np.stack((ref, mobile))
    fitted = msm.structure.least_rmsd_fit(
        Structures(coordinates=puw.quantity(xyz, "nm")),
        selection_fit=_PIVOT,
        reference_structure_index=0,
        parallel=False,
        num_threads=1,
        use_gpu=False,
        precision="double",
    )
    aligned = _nm(msm.get(fitted, coordinates=True))[1]
    aligned += ref[19] - aligned[19]
    residual = np.linalg.norm(aligned[_PIVOT] - ref[_PIVOT], axis=1).max()
    return aligned, float(residual)


def _seed(parent, core, arm):
    """A neutral explicit graph and one fixed-core MMFF initializer."""
    rw = Chem.RWMol(parent)
    rw.RemoveAtom(43)

    def attach(atom, element="C", order=Chem.BondType.SINGLE):
        new = rw.AddAtom(Chem.Atom(element))
        rw.AddBond(atom, new, order)
        return new

    alpha = attach(19)
    if arm != "methyl":
        beta = attach(alpha)
        if arm == "amide":
            attach(beta, "O", Chem.BondType.DOUBLE)
            attach(beta, "N")
        else:
            attach(beta)
            attach(beta)
    mol = rw.GetMol()
    Chem.SanitizeMol(mol)
    mol = Chem.AddHs(mol)
    _require(
        Chem.GetFormalCharge(mol) == 0
        and mol.GetNumAtoms() == {"methyl": 48, "amide": 52, "isobutyl": 57}[arm],
        "Unexpected modified graph",
    )
    _require(
        {n.GetIdx() for n in mol.GetAtomWithIdx(19).GetNeighbors()} == {2, _ALPHA},
        "Wrong attachment",
    )
    mapping = {int(src - 2230): i for i, src in enumerate(_CORE)}
    for bond in parent.GetBonds():
        i, j = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
        if 43 not in (i, j):
            _require(
                mol.GetBondBetweenAtoms(mapping[i], mapping[j]).GetBondType()
                == bond.GetBondType(),
                "Parent graph changed",
            )
    params = AllChem.ETKDGv3()
    params.randomSeed = 20601
    params.numThreads = 1
    _require(AllChem.EmbedMolecule(mol, params) == 0, "No ligand initializer")
    conf = mol.GetConformer()
    pos = conf.GetPositions() / 10
    ref = pos.copy()
    ref[:_ALPHA] = core
    aligned, _ = _fit(ref, pos)
    aligned[:_ALPHA] = core
    for i, p in enumerate(aligned):
        conf.SetAtomPosition(i, (10 * p).tolist())
    props = AllChem.MMFFGetMoleculeProperties(mol, mmffVariant="MMFF94")
    _require(props is not None, "MMFF94 parameters missing")
    field = AllChem.MMFFGetMoleculeForceField(mol, props)
    for i in range(_ALPHA):
        field.AddFixedPoint(i)
    field.Initialize()
    _require(field.Minimize(maxIts=1000) == 0, "Ligand initializer did not converge")
    np.testing.assert_allclose(
        conf.GetPositions()[:_ALPHA] / 10, core, rtol=0, atol=1e-10
    )
    stereo = Chem.Mol(mol)
    Chem.AssignStereochemistryFrom3D(stereo, replaceExistingTags=True)
    reference = Chem.FindMolChiralCenters(
        parent, includeUnassigned=True, useLegacyImplementation=False
    )
    observed = Chem.FindMolChiralCenters(
        stereo, includeUnassigned=True, useLegacyImplementation=False
    )
    # Substitution changes CIP priority at C4x. Compare chirality with
    # the same ordered neighbors instead of requiring unchanged R/S labels.
    _require(
        len(reference) == 10 and [i for i, _ in observed] == [i for i, _ in reference],
        "Changed stereocenters",
    )
    for i, label in reference:
        before, after = parent.GetAtomWithIdx(i), stereo.GetAtomWithIdx(mapping[i])
        _require(
            label != "?"
            and [mapping[a.GetIdx()] for a in before.GetNeighbors()]
            == [a.GetIdx() for a in after.GetNeighbors()]
            and before.GetChiralTag() == after.GetChiralTag(),
            "Inverted mapped stereocenter",
        )
    return mol


def _torsions(arm):
    angles = range(-180, 180, 30)
    quartet = [[1, 2, 19, _ALPHA]]
    if arm == "methyl":
        return quartet, np.array(list(angles))[:, None]
    return quartet + [[2, 19, _ALPHA, _BETA], [19, _ALPHA, _BETA, _TIP]], np.array(
        list(product(angles, (-60, 60, 180), angles))
    )


def _topology(graph):
    system = msm.convert(graph, to_form="molsysmt.MolSys")
    sites = msm.interactions.hbonds.get_hbond_sites(
        system, method="smarts_donor_acceptor"
    )
    return (
        system,
        {tuple(map(int, p)) for p in sites["donor_hydrogen_pairs"]},
        set(map(int, sites["acceptor_atom_indices"])),
    )


def _panel(mol, arm):
    system, dh, acceptors = _topology(mol)
    _require(19 in acceptors and not any(d == 19 for d, h in dh), "O8x ether roles")
    _require(
        {i for i in acceptors if i >= _ALPHA} == ({_TIP} if arm == "amide" else set()),
        "Arm role",
    )
    quartets, angles = _torsions(arm)
    base = mol.GetConformer().GetPositions() / 10
    system.structures = Structures(
        coordinates=puw.quantity(np.repeat(base[None], len(angles), axis=0), "nm")
    )
    msm.structure.set_dihedral_angles(
        system,
        dihedral_quartets=quartets,
        angles=puw.quantity(angles.astype(float), "degrees"),
        pbc=False,
        in_place=True,
    )
    xyz = _nm(msm.get(system, coordinates=True))
    actual = msm.structure.get_dihedral_angles(
        system, dihedral_quartets=quartets, pbc=False
    )
    diff = (puw.get_value(actual, to_unit="degrees") - angles + 180) % 360 - 180
    # Near 0 and 180 degrees the angle readback can differ by 1.21e-6 degrees.
    _require(np.isfinite(xyz).all() and np.max(abs(diff)) < 1e-5, "Torsion mismatch")
    np.testing.assert_allclose(
        xyz[:, :_ALPHA] - base[None, :_ALPHA], 0, atol=1e-10, rtol=0
    )
    return system, xyz, angles, dh, acceptors


def _lobes(system, n):
    data = msm.interactions.hbonds.get_hbond_site_directions(
        system, selection=[_TIP], pbc=False
    )
    np.testing.assert_array_equal(data["site_atom_indices"], [_TIP])
    np.testing.assert_array_equal(
        data["direction_structure_positions"], np.repeat(np.arange(n), 2)
    )
    lobes = np.asarray(data["directions"]).reshape(n, 2, 3)
    np.testing.assert_allclose(np.linalg.norm(lobes, axis=2), 1, atol=1e-8, rtol=0)
    return lobes
