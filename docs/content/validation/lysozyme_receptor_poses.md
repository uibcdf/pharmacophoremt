# T4 lysozyme receptor structures and pose recovery

These studies exercise receptor-specific exclusions, placed-pose
evaluation and matched-budget placement against experimental cavities.
The case includes the apolar L99A mutant and the polar L99A/M102Q mutant.
Their assay outcomes belong to their respective variants.

## L99A receptor structures

The benzene-bound `181L` reference and three sampled protein structures
form the archived BindingMT handoff. The experimental 0.1 export
reproduced the 192 archived decisions after binding each receptor to its
query by occurrence ID. The separate 19-compound comparison completed
3,648 evaluations and gave identical static and ensemble binary calls.

The deposited-pose controls compared closed `4W52`, intermediate `4W57`
and open `4W59` cavity structures. Three deposited open-state ligands
passed the open reference and clashed with Val111 in the closed and
intermediate references. Centering and orienting generated aromatic
rings improved the best accepted pose in five crystal controls. One
`7LX6` placement at 1.98 Å RMSD passed only the open primary reference.
[Cavity structures](https://doi.org/10.1073/pnas.1500806112) ·
[Prospective structural data](https://doi.org/10.1073/pnas.2106195118) ·
[Mapped handoff and original measurements](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md)

## Polar cavity pilot

The geometric query uses the protein heavy-atom coordinates of `1LGU`
with the β-mercaptoethanol removed from its cavity. The phenol ring in
`1LI2` defines the reference center and plane. Each arm uses the same
96 placements per compound, with the same conformers and ring centers.
The oriented arm rotates the selected ring normal toward the query
normal. Test crystal poses provide RMSD references.

| Experimental case | Accepted poses, centered | Accepted poses, oriented | Best accepted RMSD, centered → oriented |
| --- | ---: | ---: | ---: |
| Thieno[3,2-b]thiophene, `3HUQ` | 10 | 89 | 1.16 → 0.85 Å |
| 4,5,6,7-Tetrahydroindole, `3HUA` | 9 | 83 | 1.66 → 0.91 Å |
| 7-Amino-5-hydroxy-s-triazolo[1,5-a]pyrimidine, binding not detected | 9 | 81 | — |
| 2-Aminobenzimidazole, binding not detected | 9 | 83 | — |
| Adenine, binding not detected | 6 | 81 | — |

The two `3HUQ` alternatives both enter the symmetry-aware RMSD check.
The weak binder `3HTF` has two simultaneous ligand instances. In the
separate single-ligand diagnostic for its canonical instance, the
accepted count rose from 10 to 94 and the best RMSD fell from 1.99 to
0.75 Å. Joint recovery of the two ligands was outside the diagnostic.

Independent checks reproduced all 1,152 pose decisions and the crystal
RMSDs. Orientation improved pose recovery for the two primary binders
and increased geometric matches for all three nondetections. Both arms
accepted at least one pose for every primary compound. The measurements
describe this small cohort under its reported assay conditions.
[Boyce et al., crystal binders](https://doi.org/10.1016/j.jmb.2009.09.049) ·
[Graves et al., experimental nondetections](https://doi.org/10.1021/jm0491187) ·
[Pilot records and replay instructions](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/receptor_ensemble_screening.md#polar-cavity-placement-results--2026-12-05)

For the public entry points behind these studies, see
[receptor hypotheses](../cookbook/prepared_receptor_workflow.md),
[excluded volumes](../cookbook/excluded_volumes.md) and
[prepared pose search](../cookbook/prepared_search_workflow.md).
