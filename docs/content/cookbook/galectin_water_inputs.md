# Can we count water bridges in this trajectory?

Before counting a single contact, check that the files preserve the
ligand, the solvent and the chemistry required to interpret them.
The [synthetic exercise](water_bridge_exchange.ipynb) starts with that
chemistry. Here we start with a real simulation deposit and find where
we need more evidence.

## Use the same four inputs

Use J. Choutka's [galectin-3 simulation data, version 2](https://zenodo.org/records/20086271)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
From `galectin_simulation_data_v2.rar` put these unchanged files together
in one directory.

- `structures/thiolactose.sdf`
- From `REST_trajectories/rest_thiolactose_combined/`, take
  `solvated_system.prmtop`, `solvated_system.pdb` and
  `rest_thiolactose_combined_10frames.dcd`.

Set `GAL_INPUTS` to that directory. Use the [development installation](../about/installation.md)
with OpenMM, MDTraj, RDKit and NumPy. The [measurement record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/water_bridge_observations.md#galectin-inputs)
includes file checksums and a local replay route. Reading the four
files requires no simulation or additional download.

The SDF declares stereochemistry and contains extra properties.
Ask MolSysMT to interpret stereochemistry with RDKit. Omit the extra
properties only from the in-memory projection. Keep the original file.

```python
import os
from pathlib import Path

import molsysmt as msm
from molsysmt import pyunitwizard as puw
import numpy as np

root = Path(os.environ["GAL_INPUTS"])
top = str(root / "solvated_system.prmtop")
dcd = str(root / "rest_thiolactose_combined_10frames.dcd")
system = msm.convert([top, dcd], to_form="molsysmt.MolSys")
ligand = msm.convert(
    str(root / "thiolactose.sdf"),
    to_form="molsysmt.MolSys",
    stereo_engine="rdkit",
    discard_properties=True,
)
```

## Check the coordinates and the ligand

Verify that all ten structures contain the expected number of finite
positions and a box with positive volume. Compare element order with
the PDB. A matching count alone would miss many permutations.

```python
xyz = puw.get_value(msm.get(system, coordinates=True), to_unit="nm")
boxes = puw.get_value(msm.get(system, box=True), to_unit="nm")
assert xyz.shape == (10, 23767, 3) and np.isfinite(xyz).all()
assert boxes.shape == (10, 3, 3) and np.isfinite(boxes).all()
assert (np.linalg.det(boxes) > 0).all()
print("Coordinates", xyz.shape, "time", msm.get(system, time=True))

# The PDB is an independent check on element order, not the source of the poses.
elements = msm.get(system, element="atom", atom_type=True)
pdb_elements = [
    line[76:78].strip().capitalize()
    for line in (root / "solvated_system.pdb").read_text().splitlines()
    if line[:6] in ("ATOM  ", "HETATM")
]
assert elements == pdb_elements
```

Compare the ligand with the independent SDF under the proposed atom
order. Include every bond touching the ligand so an unexpected link
to the receptor would also fail this check.

```python
ids = msm.select(system, selection='group_name=="UNK"')
assert list(ids) == list(range(2230, 2275))
assert [elements[i] for i in ids] == msm.get(ligand, element="atom", atom_type=True)

def edges(item):
    pairs = msm.get(item, element="bond", bonded_atom_pairs=True)
    return {tuple(sorted(pair)) for pair in pairs}

pairs = edges(system)
reference = edges(ligand)
ligand_ids = set(ids)
touching = {(i, j) for i, j in pairs if i in ligand_ids or j in ligand_ids}
assert len(reference) == 46
assert touching == {(ids[i], ids[j]) for i, j in reference}
protein = set(msm.select(system, selection='molecule_type=="protein"'))
print("Ligand atoms", len(ids), "edges", len(touching))
print("Protein selection", len(protein), "overlap", len(protein & ligand_ids))
```

Here the 45 atoms and all 46 endpoint pairs agree. That does not
establish the chemical state. The source AMBER molecule sizes begin
with 2230, 45 and 3. At MolSysMT `950998d1` the protein selection also
included the 45 ligand atoms. [MolSysMT #812](https://git.uibcdf.org/MolI/molsysmt/issues/812)
now has a verified fix. The [retested reader](https://git.uibcdf.org/MolI/molsysmt/src/commit/d02ab62439887324cf07e7f36104a3471e9318c2)
kept all 7,166 molecules separate with the topology alone and with the
DCD. Check the partition before using a protein selection. Keep the AMBER
file as input so the reader has its molecule table.

```python
sizes = [2230, 45] + [3] * 7164
for item in (top, [top, dcd], system):
    assert msm.get(item, n_molecules=True) == len(sizes)
    membership = msm.get(item, element="atom", molecule_index=True)
    np.testing.assert_array_equal(membership, np.repeat(np.arange(len(sizes)), sizes))
    assert list(msm.select(item, selection='molecule_type=="protein"')) == list(range(2230))
```

## Inspect the water records

The deposited topology puts the water groups last in O, H, H order.
Test this convention for these files only. Require two bonds per
group, correct membership and no extra links to these atoms.

```python
water_ids = msm.select(system, selection='group_name=="HOH"')
assert list(water_ids) == list(range(2275, 23767))
waters = np.asarray(water_ids).reshape(-1, 3)
groups = np.asarray(msm.get(system, element="atom", group_index=True))[waters]
assert np.all(groups == groups[:, :1]) and len(np.unique(groups)) == len(waters)
assert np.all(np.asarray(elements)[waters] == ["O", "H", "H"])
expected = {(o, h) for o, h1, h2 in waters for h in (h1, h2)}
assert {(i, j) for i, j in pairs if j >= 2275} == expected
print("O-H-H groups", len(waters), "O-H bonds", len(expected))
```

This gives 7,164 groups and 14,328 O–H bonds. These counts establish
the solvent inventory. There is one more check before using the
hydrogen directions.

## Decide whether a path can be assessed

```python
report = msm.physchem.get_chemical_readiness(system, structure_indices=0)
print("Connectivity", report["connectivity"]["declared_completeness"])
for key in ("formal_charge", "bond_order", "covalent_multiplicity",
            "atom_is_aromatic", "bond_is_aromatic"):
    print(key, report["fields"][key]["status"])
try:
    sites = msm.physchem.get_water_sites(system)
except msm.StructuralInconsistencyError as error:
    if "formal_charge" not in str(error):
        raise
    print("Water sites unassessed. Missing formal charge metadata.")
else:
    print("Review the chemical evidence", len(sites["water_atom_indices"]))
```

Connectivity is declared complete. All five requested fields were
missing at the reviewed revision. MolSysMT correctly stopped at the
missing formal charges. A force-field partial charge has a different
meaning. Filling all formal charges with zero would also change the
chemical model.

Keep the raw bridge count **unassessed**. [MolSysMT #813](https://git.uibcdf.org/MolI/molsysmt/issues/813)
now has an [executable preparation](https://git.uibcdf.org/MolI/molsysmt/src/commit/d02ab62439887324cf07e7f36104a3471e9318c2/devtools/tests/test_galectin_water_sites.py)
that checks both solutes and two mapped waters, including a round trip
through H5MSM. Even with that preparation this REST2 sample supports structural
checks. Its source script joins three runs, fits the coordinates and
subsamples them. The converted system has no time axis. The order of
these ten structures cannot establish a residence time or transition rate.
See the [validation case](../validation/water_bridge_exchange.md#what-can-we-check-in-a-real-complex)
for the next checks.

**Continue with the [mapped structures](galectin_water_paths.ipynb).**
The next exercise uses a separate declared chemical model and verifies
its mapping to these original inputs. The raw carrier result above
remains unassessed.
