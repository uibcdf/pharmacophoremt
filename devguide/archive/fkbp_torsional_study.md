---
summary: Compare finite torsional modes, direct angle changes and frozen FKBP rotamers at equal budgets.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/228
status: resolved
opened: 2027-01-01
closed: 2027-01-02
verification: measured
area: [modeling, validation, elastnetmt]
guard: devtools/tests/scientific/test_fkbp_torsional_study.py
normative: devguide/fkbp_torsional_study_sequence.md
blocked_by: []
supersedes: []
---

# Compare finite torsional proposal bases on known FKBP windows

Liliana M. Moreno-Vargas, 2027-01-02.
[Registration](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/6369e7134bbc4e7406308dffd965a49c57679976/devguide/fkbp_torsional_study_sequence.md)
and [predictions](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/c35b3e20e7a08fbd55617fe44124e673d8b7d1df/devguide/evidence/fkbp_torsional_study_predictions_20270101.json)
precede the primary receiver. The
[supplemental design](https://git.uibcdf.org/MolI/pharmacophoremt/src/commit/fff5b13876dafaa673256397e077e20360c39b54/devguide/fkbp_torsional_study_sequence.md#supplemental-four-angle-control)
was registered after the primary outcome and before the
supplemental execution. See the [ten milestones](../fkbp_torsional_study_sequence.md#decisions),
[validation case](../../docs/content/validation/fkbp_torsional_study.md)
and [executed cookbook](../../docs/content/cookbook/fkbp_torsional_study.ipynb).

## Inputs and matched budgets

Reuse 24 isolated FKBP12 and FKBP25 structures and the frozen
rotamer populations from [#225](fkbp_receptor_nomination.md).
Check the source coordinate receipts, atom axes and inherited
three-donor directional class centers. The ATLAS collection
license and original acquisition are recorded with those
receipts. The four source replicas and their outcomes were
already inspected. Predictor inputs are limited to the
isolated parent package.

The [driver](../../devtools/fkbp_torsional_study.py) models all
Cα atoms plus the complete Tyr and limiting Asp. Select the
two heavy torsions and phenolic hydroxyl torsion of Tyr and
the two heavy torsions of Asp. Four- and five-dimensional
spectra are available for all 24 parents. Use one 24-structure
budget per parent and method, with 12 draws at each 15° and
45° peak angular cap. The covalent modal basis and identity
basis use the same signs and canonicalized distributions.
The frozen 24-rotamer baseline has two rankings with the
same clearance and separation rules as the new proposals.
The receiver uses 0.05 nm as the primary distance and
0.025 and 0.10 nm for sensitivity.

## Measured geometry and windows

The new methods preserve exterior atoms after pocket
alignment, covalent lengths and boundary valence angles.
The maximum deviations over all three primary torsional
arms are 1.22 × 10⁻¹⁴ nm on exterior atoms,
2.23 × 10⁻¹⁵ nm on bonds and 1.96 × 10⁻¹⁴ radians at the
boundary. All 1,728 structures pass the covalent check.
The donor and contact screen admits 570 direct, 576 full
modal and 570 restricted modal structures, of 576 each.
Of these, 230, 129 and 223 clear the target. The library
admits 416 of 576 and provides 267 clear structures.
All three torsional arms fill 72 slots. Both library orders
fill 63 with the same threshold and diversity rule.

At 0.05 nm the two five-angle arms match one opening apiece.
The four-mode arm matches two and both library orders match
zero. The full modal arm matches FKBP25 R2 65 ns and the
direct five-angle arm matches FKBP12 R3 80 ns. The restricted
modal arm matches both of those windows. None of the eight
windows has a same-frame class match at 0.05 nm. At 0.10 nm
the two library rankings match three windows and one class,
the full modal arm matches three windows and two classes,
and the restricted modal arm matches four windows with no
class matches. All arms give false alerts on all 16 windows
without a qualifying opening.

The restricted modal arm meets the registered comparison
against the five-angle and library controls. The
[additional matched direct control](../../devtools/fkbp_four_angle_control.py)
uses those same four angles with no hydroxyl rotation. It
keeps 72 slots, matches two windows at 0.05 nm and four at
0.10 nm, and alerts on all 16 no-opening windows. It shares
the FKBP12 R3 80 ns match with restricted modes and matches
FKBP25 R2 35 ns instead of R2 65 ns. This identifies a
sensitivity to the sampled degrees of freedom and leaves
two alternative proposal bases with the same aggregate
recovery. Keep both for new trajectory qualification under
[PharmacophoreMT #226](../pending_proposals/fkbp_elastic_nomination_replication.md).
The provider receives the covalent verification and blind
test requirements through [ElastNetMT #13](https://git.uibcdf.org/MolI/elastnetmt/issues/13).

## Shared run and verification

The shared validation location is
`phmt-torsional-study-20270102.t0NTzLbu/`. Keep the raw
candidate geometries, both spectra, direct supplement and
readback with the source checksums. The 161-file
`SHA256SUMS` inventory has SHA-256
`141ec939ecc8f6776b16ff8c66b5bafba6ab21c12ec395b355fb69e321d2cd92`.
The MolI group can read the files. PharmacophoreMT owns
retention and should review it on the next independent intake.

- `forecast/` holds candidates and native ElastNetMT
  spectra and samples. The [primary lock](../evidence/fkbp_torsional_study_predictions_20270101.json)
  has SHA-256 `fd2ef0001a14d1bfdcd419c5417caca69a390736b4a057ee7b55fb535f94ae22`.
- `receive/` contains the [primary aggregate](../evidence/fkbp_torsional_study_20270101.json)
  with SHA-256 `6e4dfa59ae5f43716fc7276d25d5f46152031e180825efe39089a651ed367f3f`.
- `supplement/` binds 576 coordinate structures to the
  [four-angle result](../evidence/fkbp_four_angle_control_20270101.json)
  with SHA-256 `03ab7baeebd9676518ec87e4473228c954a6b6505cc47c83aab072da0757ca93`.

The [receiver](../../devtools/receive_fkbp_torsional_study.py)
checks the hashed inputs before reopening 1,752 parent
or torsional coordinates, 576 library structures and 1,200
future frames. It reconstructs signed angular sampling,
both library ranks, covalent geometry and all decisions.
The supplement independently reopens and checks its 576
generated structures. The `source.sha256` file binds the
drivers and worked example. The run uses Python 3.14.10 in
`MolI_dev@3.14` with the editable ElastNetMT base
`ef7737bf` and MolSysMT `a76597dd3`. The provider checkout
adds torsional-direction functionality during readback, and
the two sampling callables used here retain their bodies.
The optional beartype dependency is unavailable. Heavy
jobs run serially, one numerical thread, on CPU 18 at nice
19 and idle I/O priority, with 6 GiB virtual address, 640 s
soft CPU and 780 s wall limits.

The 164 selected scientific tests pass and all four notebook
cells execute. The strict Sphinx build passes with 154 HTML
pages and 18,043 local references and images checked.
[Deferred source, installed, remote and public checks](../pending_bugs/full_ci_routes_and_skipped_push_recovery.md#fkbp-finite-torsional-modes--2027-01-02).
