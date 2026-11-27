---
summary: Supply the bounded native regional receptor case for BindingMT.
issue: https://git.uibcdf.org/MolI/pharmacophoremt/issues/86
status: resolved
opened: 2026-11-24
closed: 2026-11-24
verification: measured
area: [bindingmt, recognition, receptor projections]
guard: tests/test_binding_site_regional_case.py
blocked_by: []
supersedes: []
---

# BindingSite Case H regional recognition and projection

PharmacophoreMT supplies one analytical regional case on 2026-11-24. LMMV
and dprada maintain this case. It continues historical PharmacophoreMT #226
and supplies the recognition and projection evidence requested in the
[BindingMT receiving ledger](https://git.uibcdf.org/MolI/bindingmt/src/branch/main/devguide/binding_site_owner_receiving.md#h-one-regional-receptor-workflow).

## Source and region supplied

The [original H5MSM](../../tests/data/feature_snapshot/water.h5msm) is an
authored synthetic water fixture prepared with public MolSysMT construction
and native writing. Its [declaration](../../tests/data/feature_snapshot/declaration.json)
and [parent manifest](../../tests/data/feature_snapshot/parents.json)
preserve the original preparation and its provider identity. The file was
first committed at `bd6e1bbf5c301321799ad8258c73af212458c0ee`. It has
125256 bytes and SHA-256
`0e8d133a0a24b5b40c561a1514d7d405d366596c123854268608f10fe49cb1a6`.
The source atom axis is `[H0, O1, H2]`, with bonds `[0,1]` and `[1,2]`,
formal charges `[0,0,0]`, no group axis, one structure at index `0`, and
one associated chemical state at index `0`. The archived Cartesian positions
in nm are `[[0.1,0,0],[0,0,0],[0,0.1,0]]`.

[S0](../evidence/binding_site_regional_case_20261124/site-S0.json) declares
one source atom `[1]` as `declared_members` in the `membership` view with
unknown binding support. Its source identity couples `feature-snapshot:water`
to the H5MSM hash. [The original resolved region](../evidence/binding_site_regional_case_20261124/region-source.json)
exports only local atom `[1]`, with complete coverage on the original axes.

## Boundary policy and retained projection supplied

We explicitly expand the **recognition context** to `[0,1,2]` on the
prepared source. The original Site still contains only oxygen `[1]`.
Call `modeler.capture_features` with the target-local structure and chemical
state from `region["projection"]["axes"]`. Request `["hb donor", "hb acceptor"]`
and keep the same complete prepared molecular object for both observations.
Both donor pairs cross the membership boundary. The provider only retains
pairs whose two atoms are in the recognition selection. Expansion includes
existing hydrogens and changes no chemistry.

| Recognition selection on the original axes | Donors | Acceptors |
| --- | --- | --- |
| Site atom `[1]` | Zero, `evaluated_empty` for this selection | `[1]` |
| Complete context `[0,1,2]` | Index 0 `[1,0]`, direction `[1,0,0]`; index 1 `[1,2]`, direction `[0,1,0]` | Index 2 `[1]` |

Retain only the donor `[1,0]` in `modeler.from_receptor_projections`.
Supply that feature's observed dimensionless direction, distance `0.28 nm`,
radius `0.02 nm`, and an explicit label. The expected H contains one
essential, weight-one spherical complementary acceptor centered at
`[0.28,0,0] nm`; feature indices `[1,2]` are omitted. Geometry is checked
to absolute tolerance `1e-12 nm`. Feature index is local to each inventory.
The projection parameters are analytical controls. This observation makes no
claim about a bound pose or a biological binding site.

## Correspondence and refusals supplied

The public `molsysmt.permute_atoms(source, [2,0,1], return_report=True)`
control maps original atoms to local targets with `[1,2,0]`. Pass the native
atom-map report and `structure_correspondence=[0]` to
`BindingSite.resolve_region`. [The mapped region](../evidence/binding_site_regional_case_20261124/region-mapped.json)
retains the original source member `[1]` and exports target atom `[2]`.
Both structure and chemical-state positions remain 0. The retained donor is
now feature index 1 with target atoms `[2,1]`. It projects the same geometry.
The other donor and the acceptor are omitted at local indices `[0,2]`.

BindingSite rejects a missing atom map, a target structure index of 1, or a
conflicting chemical state of 1 on this input. A request to decode the
uncaptured aromatic family is refused as `PHMT-E334`; donor absence at
`[1]` is separately recorded as evaluated empty. BindingSite membership and
PHMT selection admission are separate. An empty atom selection is outside
this PHMT capture profile and is explicitly refused. The capture profile
retains its limits on the complete source and result (256 atoms, 64 features,
2 MiB). The only projection here is the single supplied hypothesis. No
enumeration budget, exclusion or zero-weight essential site is exercised.

## Native persistence supplied and receiving deferred

The [observations and original attribution](../evidence/binding_site_regional_case_20261124/observation.json)
record the covered families, both atom axes, effective frame and state,
caught regional errors and hashes of the preserved artifacts.
[The native inventory](../evidence/binding_site_regional_case_20261124/inventory.json)
uses `FeatureInventoryPayload.from_capture(..., payload_profile="native-classical-v1")`
and `to_bytes()`. Read it through `from_bytes(..., payload_profile="native-classical-v1")`
and `to_inventory(required_families=["hb donor","hb acceptor"])`.
This preserves the source capture identity and the evaluated families;
the caller retains responsibility for its association to the H5MSM.
[Hypothesis H](../evidence/binding_site_regional_case_20261124/hypothesis-H.json)
uses `phmt.io.to_json` and `phmt.io.load_json`. The cold guard checks that
both native readers replay without molecular recognition. The recorded
readback added zero attribution uses.

BindingMT owns admission and qualification of the saved S0/H/S1 association.
Revisit that step when the receiving profile can check the saved S0, region,
policy, H identity and applicability on read. Missing H should remain an
unresolved reference at that boundary. Larger sources, additional unit
backends and changed state axes need separate evidence. The existing
charge/unyt and angle-policy issues keep their scopes.

## Reproduction and measured scope

Use the verified editable `MolI_dev@3.14` environment. The
[case recorder](../../phmt_test_support/binding_site_regional_case.py)
requires existing local BindingMT and MolSysMT. The PHMT regression module
uses the saved evidence and has no BindingMT runtime dependency.

```bash
python -B -m phmt_test_support.binding_site_regional_case /tmp/case-h-new
python -B -m pytest tests/test_binding_site_regional_case.py tests/test_feature_capture.py tests/test_receptor_projections.py --receptor=llm
```

The recorder uses application-scoped Pint parsing and quantities with
`nm, ps, K, mole, dalton, e, kJ/mol, kJ/(mol*nm), kJ/(mol*nm**2), radians`.
The native replay guard exercises the alternative length scale `pm`.
Region records get new identifiers on a fresh run. Compare the expected
membership, feature identities, policies and geometry with the recorded
observation. The original files have fixed byte identities.
[The execution receipt](../evidence/binding_site_regional_case_20261124/execution.json)
retains the used provider and resource identities. This increment qualifies
the local owner handoff, with the shared installed, public and release gates
still pending under their existing records.

## BindingMT acceptance and PharmacophoreMT consumer check — 2026-11-24

BindingMT's [receiving record](https://git.uibcdf.org/MolI/bindingmt/src/commit/678a0e976a65eebd966eb77fa3bedd89502a7f2a/devguide/binding_site_pharmacophore_association.md#bindingmt-acceptance-of-the-finite-case-h-handoff)
records verification of the eight delivered file identities and 11 passing
association and replay tests.
The agreed scope is the finite regional Case H with a preserved original Site,
an explicit expanded recognition context and one retained complementary
projection. The saved association and its exact native hypothesis replay under
the two tested Pint policies. [Shared acceptance tracking](https://git.uibcdf.org/MolI/bindingmt/issues/43)

The PharmacophoreMT consumer check used the original eight files and
BindingMT's public association API. It saved S1 under `nm/ps`, reread it under
`pm/fs` and explicitly loaded the exact saved H through `load_pharmacophore`.
The replay kept source member `[1]`, recognition atoms `[0,1,2]`, and the
retained donor `[1,0]`. Both recognition entry points were blocked. Python
registered the returned native model and drew its overlay through the
PharmacophoreMT addon on a view containing the original three-atom system.
The registered site retained center `[0.28,0,0] nm`, radius `0.02 nm`,
essential status and weight one. Overlay removal preserved the system and a
caller-owned shape. All eight input files kept their hashes.

After the linked BindingMT recipe produces the saved S1, the consumer calls
are `site.load_pharmacophore(hypothesis_path)`,
`view.addons.pharmacophoremt.models.add(model)` and
`view.addons.pharmacophoremt.scene.show(revision)`. This is Python API
interoperability for the finite case. Direct addon panel import of the
association and reassessment of changed molecular inputs are separate work.

The run used `MolI_dev@3.14` with BindingMT `678a0e9`, PharmacophoreMT
`2113254`, MolSysMT `be9aadc06` and MolSysViewer `2a58c31d`. One logical CPU
and one numerical thread were allowed, with a 3 GiB address-space limit and
a 40-second deadline. Maximum process RSS was 306 MiB.

## Addon panel follow-up — 2026-11-26

The PharmacophoreMT panel now opens S1 and its explicitly supplied exact
hypothesis. The live case checks all three atom sets and visualizes the
original complementary acceptor in the existing linked scene.
[Implementation and receipt](../viewer_addon_workflow.md#open-the-saved-bindingsite-case-h)
