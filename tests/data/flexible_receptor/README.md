# Two deposited poses in three L99A receptor choices

Run [the crystal notebook](../../../docs/content/cookbook/lysozyme_crystal_contrast.ipynb)
from a source checkout. The [measured case](../../../devguide/dynamics_and_msm.md#crystal-contrast-result--2026-12-28)
links the protocol, original 2026-12-04 archive and commands for repeating the
[extraction](../../../devtools/prepare_l99a_contrast.py) and native checks.
No external data are needed to run the notebook.

The source structures are [4W52](https://www.rcsb.org/structure/4W52) and
[4W59](https://www.rcsb.org/structure/4W59) by Merski and colleagues
([PNAS, 2015](https://doi.org/10.1073/pnas.1500806112)). See the
[wwPDB CC0 policy](https://www.rcsb.org/pages/usage-policy) for the
deposited data. The [181L reference](https://www.rcsb.org/structure/181L)
supplies the aligned coordinate system and the original PHMT aromatic
disk. The previous alignment panel also included 4W57, 7LOD, 7LOG and
7LX6. They define the common fit set only.

- `protein.csv` gives each observed protein heavy atom in nm, keyed by
  receptor choice and residue name, author residue number and atom name.
  All three choices use author chain A, structure index 0. The suffix is
  the selected protein alternate. A is used at every split except for
  residues 106–114 in 4W59-B. No missing atoms were added.
- `poses.json` contains disk and sphere lengths in nm, a unit normal, the
  ordered 35 protein keys and two rigid carbon-only heavy-atom poses.
  The atoms and positions follow the SMILES order. Both occurrences
  use author residue 200 in chain A. BNZ has no alternate label (`.`).
  3GZ is the deposited A pose. The test transfers it unchanged to B.
- `transforms.json` gives both fits to 181L. For a row vector in nm,
  use `(point - rotation_center) @ rotation.T + rotation_center + translation`.
  Both 4W59 alternatives use the same transform. The inputs above are
  already aligned.

The controls test one geometric rule. Crystal occupancy, ligand pose
compatibility and binding affinity are separate quantities.
