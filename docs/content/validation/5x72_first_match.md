# Can a pharmacophore recover a later 5X72 pose?

**Yes, in seven searches for P59.** The first pose missed the experimental
position every time. The first match recovered it once at rank three and
six times at rank four. In nine other searches the same filter chose a
pose outside the recovery limit. Eight searches ended with no selection.

## How did we choose the poses?

In [5X72](https://git.uibcdf.org/MolI/bindingmt/src/commit/20b6f686491b0e50c3d2122f21dbcfd49316825e/devguide/validation/5x72_root_order_workflow.md),
P59 and P69 occupy different sites on PDE-delta. BindingMT retained
99 poses from 24 searches with both ligands removed from the receptor.
Each search returned poses of one ligand. We kept both atom orders,
three seeds and two search efforts. Repeated runs on the same system
provide limited evidence about transfer to new systems.

For each ligand we took the first pose from a separate search with the
other ligand present. This gave a query from the central aromatic ring.
We fixed the input choice before filtering. We did not use the
experimental pose of the searched ligand to place the query. The
companion's experimental coordinates were available. These queries
therefore depend on a known complex.

The anchor choice had consequences. The first occupied pose of
[P59](https://git.uibcdf.org/MolI/bindingmt/src/commit/20b6f686491b0e50c3d2122f21dbcfd49316825e/devguide/validation/5x72_occupancy_workflow.md)
was 0.78 Å from its experimental pose. For
[P69](https://git.uibcdf.org/MolI/bindingmt/src/commit/20b6f686491b0e50c3d2122f21dbcfd49316825e/devguide/validation/5x72_reciprocal_workflow.md)
the distance was 5.53 Å by the same whole-ligand measure. We retained
both anchors. A ring match to the second one is particularly weak
evidence for recovering the experimental pose.

We compared the first returned pose with the **first match in the original
order**. The sphere permits any aromatic ring within 4 Å of the query
center. The disk also requires the ring planes to be within 30° of parallel.
The final rule adds 24 exclusion spheres of radius 1.2 Å at the heavy
atoms of the experimental companion. A pose that enters any sphere fails.

## What did each rule select?

Recovery means a positional RMSD of at most 2.5 Å over the 24 mapped
heavy atoms. We preserved BindingMT's original criterion without fitting
or symmetry correction. A blank choice in the [job table](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/6439b79c1ebad814d74c51e484099b43fcbc16b5/devguide/evidence/5x72_first_match_20261227.csv)
means no pose passed. All 24 searches were assessed.

| Ligand and rule | Recovered | Outside limit | No selection |
| --- | ---: | ---: | ---: |
| P59, first returned | 0 | 12 | 0 |
| P59, sphere | 7 | 3 | 2 |
| P59, disk | 7 | 3 | 2 |
| P59, disk with exclusions | 7 | 3 | 2 |
| P69, first returned | 0 | 12 | 0 |
| P69, sphere | 0 | 11 | 1 |
| P69, disk | 0 | 6 | 6 |
| P69, disk with exclusions | 0 | 6 | 6 |

For P59, center distance alone found every available recovery. A
companion exclusion rejected one additional pose after an earlier
match. This left all first choices unchanged. P69 had no recovered
pose among its 49 candidates. Orientation reduced the number of
incorrect choices from eleven to six.

## What remains uncertain?

The historical outcomes motivated this retrospective challenge.
There was no successful first pose to lose. The [181L study](181l_pose_annotations.md)
had successful first poses but no later recovery to find. Different
queries and recovery criteria prevent pooling those results. A stronger
test needs both kinds of recovery and misses in a common independent panel.

The [protocol](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/6439b79c1ebad814d74c51e484099b43fcbc16b5/devguide/receptor_ensemble_screening.md#a-later-pose-in-5x72--protocol-2026-12-27)
and [driver](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/6439b79c1ebad814d74c51e484099b43fcbc16b5/devtools/compare_5x72_filter.py)
retain the original ranks and scores. All 297 decisions agreed with an
independent calculation under both length policies. No docking ran and
the public score is unchanged.
