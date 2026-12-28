# Which saved 181L poses match the aromatic site?

The filter kept the first pose in 13 jobs. In the other job, it rejected
both poses. Neither was close to the observed benzene.

This is an interoperability pilot on [T4 lysozyme L99A](lysozyme_receptor_poses.md).
BindingMT ran the [original comparison](https://git.uibcdf.org/MolI/bindingmt/src/commit/27aa8d0e19ddab075490b8edfb9b95203c2d62b7/devguide/validation/data/site_ensemble_181l/docking_comparison_2026-12-03/README.md)
with Vina 1.2.7. PharmacophoreMT evaluated the saved coordinates in
place. The annotation preserves every docking score, original rank and
receptor occurrence. It requires no search or coordinate adjustment.

## Does filtering improve the first choice?

**Both rules recovered benzene in 13 of the 14 jobs.** We used BindingMT
to verify all 29 benzene poses in a companion study. For each job we
compared the first returned pose with the first match in the original
order, counting jobs shared by two arms once. If no pose matches, the
filter makes no selection. A missing atom map leaves the comparison
for that job unresolved.

| What happened in one job? | Jobs |
| --- | ---: |
| Both choices recovered the observed pose | 13 |
| Only the first returned pose recovered it | 0 |
| Only the first match recovered it | 0 |
| Neither recovered it | 1 |
| Unresolved | 0 |

All 13 selected poses already ranked first. In `benzene-r2-s17` neither
of the two poses passed. Their symmetry-aware positional RMSDs were
9.02 and 9.05 Å, both above BindingMT's 2.5 Å limit. The filter avoided
choosing a distant pose in that job. There was no later recovery to find.

The [29-pose table](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/71b67bdec728b448175bfe0c4e21d751ce4741ed/devguide/evidence/181l_benzene_filter_20261227.csv)
shows that the aromatic site accepted all 24 recovered poses and
rejected the five others. Ring centers of matches were at most 0.095 nm
from the target. All five misses were at least 0.897 nm away. With
a 0.40 nm limit, center distance alone separates these groups. Four
misses also failed orientation. No benzene pose triggered an exclusion.

This is one ligand at the site that defined both the query and the
search box. The agreement cannot establish the value of the angle or
exclusions, a ranking benefit, or performance on new ligands. The
[protocol and replay](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#benzene-filter-results--2026-12-27)
preserve the earlier annotations and the independent checks.

## What was available in the original archive?

Eight of the nine poses with saved atom maps matched the site. The
ninth, a para-xylene pose, missed both the center and orientation
limits. The original archive left 61 poses unassessed. The companion
covers the other 27 benzene poses. The **34 remaining para-xylene
poses** still lack verified maps.

BindingMT saved the original results of 28 distinct jobs. Some jobs
contributed to two arms of its comparison. Here each job counts once.
A name such as `pose_1` recurs in different jobs, so identify a pose
by both job ID and pose ID.

A geometry binding connects a pose to a particular structure, chemical
state and ordered atom indices in a saved molecular system. The study
selected four jobs for this extra information. It mapped only the
first pose in each selected benzene job and every pose in the two
selected para-xylene jobs.

| Ligand | Original | Outside selected jobs | In selected jobs without a binding | Evaluated | Matched |
| --- | ---: | ---: | ---: | ---: | ---: |
| Benzene | 29 | 23 | 4 | 2 | 2 |
| Para-xylene | 41 | 34 | 0 | 7 | 6 |
| **Total** | **70** | **57** | **4** | **9** | **8** |

The [70-row results table](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/181l_annotations_20261227.csv)
retains the original rank and Vina score. Read `status` first. Rows
marked `unassessed` retain the reason and have blank pharmacophore
measurements.

## What decided the original nine annotations?

The deposited 181L benzene defines an essential aromatic disk. Its
center allows a displacement of 0.40 nm and its axis allows a tilt of
30°. Reversing the plane normal leaves the angle unchanged. The
receptor occurrence supplies 35 exclusion spheres of radius 0.12 nm.
Any ligand heavy atom strictly inside a sphere vetoes the pose.

The six ring carbons determine the center and plane. Both additional
carbons of para-xylene also participate in the exclusion test. None
of the nine poses triggered an exclusion.

| BindingMT job | Native rank | Center distance (nm) | Axis angle (°) | Decision |
| --- | ---: | ---: | ---: | --- |
| `benzene-r0-s229` | 1 | 0.0860 | 10.71 | Match |
| `p-xylene-r1-s17` | 1 | 0.0286 | 9.48 | Match |
| `p-xylene-r1-s17` | 2 | 0.0751 | 13.34 | Match |
| `p-xylene-r1-s17` | 3 | 0.0704 | 12.97 | Match |
| `p-xylene-r1-s17` | 4 | 0.0514 | 9.27 | Match |
| `p-xylene-r0-s197` | 1 | 0.0072 | 6.65 | Match |
| `p-xylene-r0-s197` | 2 | 0.0498 | 13.62 | Match |
| `p-xylene-r0-s197` | 3 | 1.2242 | 69.65 | Missing site 0 |
| `benzene-r3-s53` | 1 | 0.0946 | 11.47 | Match |

The rejected pose has a recognized aromatic ring. Its geometry keeps
the evaluator from assigning it to the only required site. Coverage
is zero. An unassessed pose has no coverage value.

## What can be concluded?

The two benzene poses in the original table both passed BindingMT's
2.5 Å recovery criterion. Para-xylene came from 187L and has no
registered recovery comparison in the 181L coordinate system.
Six geometric matches therefore give no estimate of para-xylene
pose recovery. The selected subset cannot establish a ranking benefit.

The [driver](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/71b67bdec728b448175bfe0c4e21d751ce4741ed/devtools/annotate_181l_poses.py)
joins by receptor occurrence ID and checks the site coordinates.
An [independent calculation](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/71b67bdec728b448175bfe0c4e21d751ce4741ed/devtools/check_181l_pose_geometry.py)
recomputed the geometry from the original pose records. The
[filter](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/71b67bdec728b448175bfe0c4e21d751ce4741ed/devtools/compare_181l_filter.py)
checks the original jobs and the earlier decisions before selecting
poses. With the [BindingMT reader fix](https://git.uibcdf.org/MolI/bindingmt/commit/41857c75ada5a2b4ad937f3b8d780cc0fd2c062d),
each study reproduces its own decisions under both nanometer and
angstrom application policies.
