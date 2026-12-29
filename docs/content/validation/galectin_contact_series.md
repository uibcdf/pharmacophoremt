# Can the ligand keep its role while a bridge breaks?

Between 2.45 and 2.50 ps the Arg144 bridge disappears. The same
water still accepts from Arg144. On the ligand side, the distance
to thiolactose O8x increases and the angle decreases. Both cross
their cutoffs. **All seven ligand roles and their atom indices stay the
same.** A different water continues to donate to O8x on a path to
Trp181. The [offline notebook](../cookbook/galectin_contact_series.ipynb)
finds the change from the time series and plots both legs.
The [hydration maps](galectin_hydration_sites.md) follow the oxygen
itself and compare its position with sites fitted to earlier frames.

## Follow the water

Read the arrows in the direction of hydrogen donation. The source
indices start at zero. Arg144 NH1 (496) donates through H507 to
water O19261. The water donates through H19262 to O8x (2249).
Arg144 NH2 (497) also donates through H509 to the same water at
2.45 ps. The two paths therefore share the ligand leg.

| Time (ps) | Water H19262 to O8x (Å) | Angle (°) | Arg144 H507 to water (Å) | Angle (°) | Complete path |
| ---: | ---: | ---: | ---: | ---: | --- |
| 2.45 | 2.304 | 128.5 | 2.043 | 151.4 | Yes |
| 2.50 | 2.577 | 118.1 | 2.078 | 151.1 | No |
| 2.55 | 2.583 | 129.8 | 2.056 | 145.3 | No |
| 2.60 | 1.785 | 156.1 | 1.964 | 154.1 | Yes |

Each leg requires H–A below 2.5 Å and D–H–A above 120° in the same
frame. At 2.55 ps the angle passes again while the distance still
fails. A rule using only D–A below 3.5 Å on both sides would miss
both failures. No alternate mediator completes the same directed
endpoint pattern at either time. We cannot tell what happened between
samples.

At 2.50 ps another path connects Trp181 NE1 (1104) through waters
8929 and 8926 to O8x. It was already present at 2.45 ps.
For design, a group that substitutes for the Arg144-facing water
would need to accept from Arg144. A ligand acceptor label alone
cannot tell us whether its position or orientation would do that.
The roles compared here omit 3D coordinates and direction vectors.

## Check the full denominator

The [sampling and selection rule](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/bd8f03b3ebfdec1ea0abaa7a336e6f29da24ab49/devguide/pending_proposals/water_bridge_observations.md#continuous-galectin-control)
was recorded before simulation. We reserved the last 20 of 41
frames and chose the first lost directed pattern by its endpoints.
The two Arg144 nitrogens tie in time. NH1 has the lower index. The
same NH1 path occurs in 18 of the 20 reserved frames. The two
failures in the table are consecutive observations.

| Complete ligand–protein path | Occurrences | Frames with at least one |
| --- | ---: | ---: |
| One water | 38 | 19 of 41 |
| Two waters | 77 | 30 of 41 |
| Either order | 115 | 31 of 41 |

All 41 frames passed both pose checks and both searches. Ten had
no complete path. We excluded 34 paths with two ligand endpoints.
Neither [earlier O7x pattern](galectin_water_paths.md) through one
water to Glu165 or Arg186 occurred. A path to **Glu184** at 2.90 ps
uses a different residue.

## Reproduce the check

This control starts from J. Choutka's [galectin-3 deposit, version 2](https://zenodo.org/records/20086271)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Use the [original inputs](../cookbook/galectin_water_inputs.md)
for protein, thiolactose and 7,164 waters. The
[new simulation](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/sample_galectin_interval.py) used the deposited AMBER
parameters, constrained X–H bonds, flexible water angles, a 1 fs step
and 300 K at constant volume. The cubic cell has net charge about
+4 e. We discarded the first 1,000 steps as startup and saved the
interval from 1 to 3 ps at 0.05 ps spacing. The earlier combined
REST2 sample contributes no times or positions to this run.

The [analysis](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/galectin_contact_series.py) applies the same declared
chemistry as the structural case. Moving water 19261 by a whole box
preserved all single-water paths with periodicity enabled. Disabling
periodicity in that copy removed the selected path. A
[second reader](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/verify_galectin_interval.py) independently recovered all
38 one-water paths from the DCD and checked all 387 reported leg
occurrences, including ligand-only paths. It did not independently
enumerate all possible two-water paths.

Use the [paths and features](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/galectin_contact_series_20261228.json),
[leg measurements](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/evidence/galectin_contact_geometry_20261228.csv) and
[execution record](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devguide/archive/water_bridge_observations.md#timed-galectin-result)
for hashes, source versions, raw trajectory location, Ackredit
records, exact commands and limits. The [regression tests](https://git.uibcdf.org/MolI/pharmacophoremt/src/branch/main/devtools/tests/scientific/test_galectin_contact_series.py)
replay the notebook and check the classification.

**Scope.** Observation control `galectin_contact_series_20261228`
for [#203](https://git.uibcdf.org/MolI/pharmacophoremt/issues/203),
reviewed 2026-12-28. Liliana M. Moreno-Vargas owns the review.
Repeat with a new identity after input, chemistry, sampling, fitting
or provider changes. This single short run supports a geometric
comparison. It cannot establish equilibration, independent populations,
exchange kinetics, ligand improvement or screening performance.
