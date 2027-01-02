# Compare finite torsional modes with direct angles and the FKBP rotamer library

Registered on 2027-01-01 from `a9373ec` under
[PharmacophoreMT #228](https://git.uibcdf.org/MolI/pharmacophoremt/issues/228).
The [elastic study](fkbp_elastic_nomination_results.md) found
no clear position in either Cartesian arm. Its two-parent
capability check preserved bonds with finite covalent
torsional modes. Use the same 24 isolated receptors and 500 ps
windows for a matched development benchmark. The four source
replicas and the window outcomes were previously inspected.

## Ten milestones

1. **Lock the inputs.** Verify the isolated parents and source
   atom maps, #225 library populations and the measurements
   from #226. Record the editable provider revisions, site
   identities and alignment. Keep prediction inputs restricted
   to the isolated parent package.
2. **Establish the matched baseline.** Reopen the frozen 24
   MolSysMT joint rotamer slots per start. Apply the same
   heavy-bond, donor-length and contact gates, clearance
   threshold of +0.005 nm and three 0.025 nm-separated tips
   used in the torsional arms. Rank by decreasing clearance
   with provider order breaking ties. Preserve native steric
   order as a secondary ranking of the same population.
3. **Compute five finite covalent modes.** Build an ANM from
   all Cα atoms and the complete Tyr and blocked Asp residues,
   with a 1.2 nm cutoff and no periodic contacts. Use the
   five source quartets for Tyr χ1, χ2 and hydroxyl and Asp
   χ1 and χ2. Require rank five. Canonicalize each mode to
   make its largest absolute angle component positive.
4. **Sample with a common angular budget.** In each arm use
   six directions at peak angle increments of 15° and 45°,
   in both signs for 24 slots. For five modes use each mode
   and the combination `[1,-1,1,1,-1]`, normalizing each
   single-mode direction in angle space before combination.
   Use actual finite torsion realization through ElastNetMT.
   Normalize every final direction to the assigned angle cap.
5. **Control the proposal basis and hydroxyl rotation.** Apply
   the five-axis protocol directly through MolSysMT using
   the identity basis on the same physical torsions. For the
   finite-mode restriction use four quartets without Tyr
   hydroxyl, require rank four, and use each mode plus
   `[1,1,1,1]` and `[1,-1,1,-1]`. Keep the internal
   hydroxyl angle fixed and the same 24-slot budget. Count
   duplicate tips in population coverage and require spatially
   distinct retained selections.
6. **Validate covalent geometry.** Independently reopen all
   structures and confirm requested and realized angles,
   exactly identified exterior atoms after pocket alignment,
   all source covalent lengths and valence angles crossing
   the mobile boundary. For the generated torsional arms
   require agreement within 1e−8 nm or radian. Apply the
   registered steric and clearance criteria to all arms.
   Track maximum excursion and structural failures by amplitude.
7. **Freeze the ensemble.** Commit comparison slots, atom
   identity and source/coordinate hashes before invoking the
   receiver. Keep an empty list if no proposal qualifies.
   Preserve the number of missing or invalid slots.
8. **Receive and score the same windows.** Compare eight
   observed openings and 16 windows without one. Use
   0.05 nm as the primary radius and 0.025 and 0.10 nm
   for sensitivity. Count spatial matches, joint same-frame
   class matches and false alerts by protein and replica.
   Preserve the full development denominator.
9. **Archive a runnable comparison.** Retain the verification,
   case-level diagnostics, hashes and a cookbook that shows a
   recovered window or the nearest miss, plus a false alert
   or abstention. Share any provider findings with the owner.
10. **Decide what to carry forward.** Prefer a modal rule only
    if it recovers more windows at 0.05 nm than both the
    clearance-ranked library and direct torsions without more
    false alerts than either. Otherwise keep the modes as a
    coordinate-generation alternative. Record any sensitivity
    to hydroxyl rotation and the availability of a separately
    qualified new MD collection. Independent validation and
    screening remain under #226 and #194.

## Decisions

| Milestone | Observed result |
| --- | --- |
| 1 | Reopened all 24 isolated parents, mapped pocket atoms and earlier comparison receipts. |
| 2 | The 576 library structures give 416 admissible and 267 clear structures. Both library rankings keep 63 distinct selected tips in total. |
| 3 | All parents have five internal modes in the full arm and four in the restricted arm. |
| 4 | The full modal arm evaluates and admits 576 structures. Its 15° and 45° populations contain 12 and 117 clear structures. |
| 5 | The direct and restricted arms each evaluate 576 structures and each admit 570. All three arms keep 72 slots. |
| 6 | Every torsional structure preserves covalent lengths and valence angles across the exterior boundary within tolerance. Six proposals in each of the direct and restricted arms fail the separate contact filter. |
| 7 | Locked the predictors and the two library rankings at `c35b3e2`. |
| 8 | Checked 1,752 torsional or parent coordinates, 576 library structures and 1,200 future frames. At 0.05 nm the full modal and direct arms match one of eight opening windows, and the restricted modal arm matches two. |
| 9 | [Run record](archive/fkbp_torsional_study.md), [validation case](../docs/content/validation/fkbp_torsional_study.md) and [executed cookbook](../docs/content/cookbook/fkbp_torsional_study.ipynb). |
| 10 | The restricted modal arm meets the registered primary comparison. The supplemental four-angle control matches two windows as well, with a different FKBP25 case. All methods alert in the 16 no-opening windows. New trajectory qualification and a matched independent comparison remain under [#226](pending_proposals/fkbp_elastic_nomination_replication.md). |

## Supplemental four-angle control

Added after the primary receiver because the restricted modal arm
changes both the angular basis and the set of available angles.
Use the same four Tyr and Asp quartets, six directions, two caps
and signs as the restricted modal arm. Generate them in the
identity basis through MolSysMT. Keep the original three-slot
rule and apply the same receiver and geometry checks. Freeze
the rule before executing the supplement. Its results explain
the development comparison and do not change the primary fixture
or promotion criterion.

The supplemental arm retains 72 slots. It recovers 2/8 at
0.05 nm and 4/8 at 0.10 nm, with zero same-frame class
matches. It shares the FKBP12 match with the restricted modes
and reaches a different FKBP25 window. This control received
separate hashes and retains all 576 checked structures.
