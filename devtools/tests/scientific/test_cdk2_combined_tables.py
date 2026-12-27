"""Reconcile the combined CDK2 motion tables without the shared molecular files."""

import math

from devtools.tests.scientific.test_cdk2_turn_tables import _ids, _quantity, _table


def test_combining_motions_retains_all_previous_indices_and_only_counts_new_hits_once():
    files = _table("combined")
    turns = _table("turns")
    shifts = _table("tilt_centers", old=True)
    assert len(files) == 48 and files.keys() == turns.keys() == shifts.keys()
    for key, row in files.items():
        assert row["reference"] == turns[key]["reference"] == shifts[key]["reference"]
        assert row["initial_hits"] == turns[key]["initial_hits"]
        prior = _ids(turns[key]["turn_indices"]) | _ids(shifts[key]["possible_indices"])
        hits = _ids(row["reachable_indices"])
        more = _ids(row["additional_indices"])
        pending = _ids(row["unresolved_indices"])
        primary = _ids(row["primary_indices"])
        secondary = _ids(row["secondary_indices"])
        joint = _ids(row["joint_indices"])
        assert prior <= hits and more == hits - prior and not hits & pending
        assert primary | secondary <= hits and primary & secondary == joint
        assert int(row["excluded"]) == 96 - len(hits) - len(pending)
        for field, group in {
            "reachable": hits,
            "unresolved": pending,
            "independent_hits": prior,
            "additional_hits": more,
            "primary_hits": primary,
            "secondary_hits": secondary,
            "joint_hits": joint,
            "additional_primary": more & primary,
            "additional_joint": more & joint,
        }.items():
            assert int(row[field]) == len(group)


def _check_position(row, detail):
    i = int(detail["structure_index"])
    assert 0 <= i < 96 and int(detail["conformer_index"]) == i % 4
    assert row["reference"] == detail["reference"]
    assert all(
        int(detail[k]) >= 0 for k in ("ring_index", "mapping_index", "matched_ring")
    )
    radius = 4.0 if row["placement"].startswith("wide") else 1.5
    assert _quantity(detail["offset"]) <= radius
    m = int(detail["steps"])
    k = int(detail["angle_index"])
    assert m in {3600 * 2**i for i in range(6)} and 0 <= k <= m
    angle, unit = detail["turn"].split()
    assert unit == "radian" and math.isfinite(float(angle))
    if k == m:
        assert abs(float(angle)) <= math.pi + 1e-12
    else:
        assert math.isclose(float(angle), k * math.tau / m, rel_tol=0, abs_tol=1e-12)
    upper = _quantity(detail["upper_rmsd"])
    lower = _quantity(detail["lower_rmsd"])
    status = "reachable" if upper <= 2 else "excluded" if lower > 2 else "unresolved"
    assert detail["status"] == status
    assert (i in _ids(row["reachable_indices"])) == (status == "reachable")
    assert (i in _ids(row["unresolved_indices"])) == (status == "unresolved")
    assert lower <= upper and _quantity(detail["free_rmsd"]) <= upper + 1e-8
    for control in ("initial_rmsd", "turn_rmsd", "translation_rmsd", "grid_rmsd"):
        assert upper <= _quantity(detail[control]) + 1e-8
    for pdb, group in (("1HCK", "primary_indices"), ("1HCL", "secondary_indices")):
        clear = _quantity(detail[pdb + "_minimum"]) >= 1.2
        assert int(detail[pdb + "_clear"]) == int(clear)
        assert (i in _ids(row[group])) == (clear and upper <= 2)


def test_best_position_and_file_bounds_are_distinct_and_widening_cannot_exclude_a_hit():
    files = _table("combined")
    best = _table("combined_best")
    assert files.keys() == best.keys()
    for key, row in files.items():
        detail = best[key]
        _check_position(row, detail)
        assert row["best_index"] == detail["structure_index"]
        assert row["upper_rmsd"] == detail["upper_rmsd"]
        assert _quantity(row["lower_rmsd"]) <= _quantity(detail["lower_rmsd"])
        assert bool(_ids(row["reachable_indices"])) == (
            _quantity(row["upper_rmsd"]) <= 2
        )
        if key[1] in ("original", "tilt"):
            wide = files[key[0], "wide" if key[1] == "original" else "wide_tilt"]
            assert _ids(row["reachable_indices"]) <= _ids(
                wide["reachable_indices"]
            ) | _ids(wide["unresolved_indices"])
            assert _quantity(wide["lower_rmsd"]) <= _quantity(row["upper_rmsd"])


def test_all_reachable_2a6_and_n20_positions_need_tilt_and_both_motions():
    files = _table("combined")
    focus = _table("combined_tilt", indexed=True)
    for key, row in files.items():
        code, arm = key
        if code not in {"2A6", "N20"}:
            continue
        assert not int(row["independent_hits"])
        hits = _ids(row["reachable_indices"])
        assert hits == _ids(row["primary_indices"])
        if arm in ("original", "wide"):
            assert _quantity(row["lower_rmsd"]) > 2 and not hits
        else:
            assert len(hits) == (4 if code == "2A6" else 1 if arm == "tilt" else 5)
        for i in hits:
            detail = focus.pop((*key, str(i)))
            _check_position(row, detail)
            assert (
                min(_quantity(detail[x]) for x in ("translation_rmsd", "turn_rmsd")) > 2
            )
    assert not focus


def test_a_clash_at_the_new_position_preserves_previously_demonstrated_clearance():
    files = _table("combined")
    fixed = _table("turns")
    alt = _table("turn_clearance", indexed=True)
    records = _table("combined_clearance")
    assert records.keys() == files.keys()
    for key, row in records.items():
        assert row["reference"] == files[key]["reference"]
        before = _ids(fixed[key]["joint_indices"])
        before.update(
            int(i)
            for (c, a, i), r in alt.items()
            if (c, a) == key and r["status"] == "witness"
        )
        after = _ids(files[key]["joint_indices"])
        assert before == _ids(row["fixed_indices"])
        assert (
            before | after
            == _ids(row["known_indices"])
            <= _ids(files[key]["reachable_indices"])
        )
        for field, group in {
            "fixed_joint": before,
            "combined_joint": after,
            "shared": before & after,
            "only_fixed": before - after,
            "only_combined": after - before,
            "known_joint": before | after,
        }.items():
            assert int(row[field]) == len(group)
    assert int(records["DTQ", "original"]["only_fixed"]) > 0
    assert int(records["DTQ", "original"]["combined_joint"]) == 0


def test_panel_counts_keep_indices_separate_from_compound_coverage():
    files = _table("combined")
    clearance = _table("combined_clearance")
    fields = (
        "independent_hits",
        "reachable",
        "additional_hits",
        "excluded",
        "primary_hits",
        "secondary_hits",
        "joint_hits",
        "additional_primary",
        "additional_joint",
    )
    expected = {
        "original": (147, 283, 136, 869, 249, 244, 244, 123, 120, 255, 10, 9, 9),
        "tilt": (118, 250, 132, 902, 222, 204, 199, 118, 106, 211, 12, 12, 11),
        "wide": (89, 406, 317, 746, 363, 336, 336, 285, 260, 340, 10, 10, 10),
        "wide_tilt": (74, 358, 284, 794, 311, 272, 260, 246, 200, 263, 12, 12, 12),
    }
    for arm, counts in expected.items():
        keys = [k for k in files if k[1] == arm]
        assert len(keys) == 12
        assert all(int(files[k]["unresolved"]) == 0 for k in keys)
        totals = [sum(int(files[k][f]) for k in keys) for f in fields]
        totals.append(sum(int(clearance[k]["known_joint"]) for k in keys))
        totals.extend(
            sum(int(files[k][f]) > 0 for k in keys)
            for f in ("reachable", "primary_hits", "joint_hits")
        )
        assert tuple(totals) == counts
    assert sum(int(r["initial_hits"]) for r in files.values()) == 29
    assert sum(int(r["only_fixed"]) for r in clearance.values()) == 30


def test_alternates_revisit_exactly_the_joint_vetoes_at_the_fitted_centers():
    files = _table("combined")
    alternatives = _table("combined_alternates", indexed=True)
    failed = {
        (*key, str(i))
        for key, row in files.items()
        for i in _ids(row["reachable_indices"]) - _ids(row["joint_indices"])
    }
    assert alternatives.keys() == failed and len(failed) == 258
    assert sum(int(r["tested"]) for r in alternatives.values()) == 6050
    for (code, arm, _), row in alternatives.items():
        original = files[code, arm]
        assert row["reference"] == original["reference"]
        assert 16 <= int(row["tested"]) <= 17 * 128
        if row["status"] == "witness":
            _quantity(row["extra_turn"], "radian")
            assert _quantity(original["lower_rmsd"]) <= _quantity(row["rmsd"]) <= 2
            assert min(_quantity(row[p + "_minimum"]) for p in ("1HCK", "1HCL")) >= 1.2
        else:
            assert row["status"] == "excluded"
            assert all(
                row[k] == "-"
                for k in ("extra_turn", "rmsd", "1HCK_minimum", "1HCL_minimum")
            )


def test_count_each_witness_once_including_other_turns_and_earlier_centers():
    files = _table("combined")
    clearance = _table("combined_clearance")
    alternatives = _table("combined_alternates", indexed=True)
    expected = {
        "original": (39, 283, 136, 10),
        "tilt": (44, 243, 126, 12),
        "wide": (66, 402, 313, 10),
        "wide_tilt": (77, 337, 264, 12),
    }
    for arm, counts in expected.items():
        new_turns = total = additional = compounds = 0
        for (code, a), row in files.items():
            if arm != a:
                continue
            extra = {
                int(i)
                for (c, p, i), alt in alternatives.items()
                if (c, p) == (code, arm) and alt["status"] == "witness"
            }
            joint = _ids(row["joint_indices"]) | extra
            assert (
                _ids(clearance[code, arm]["known_indices"])
                <= joint
                <= _ids(row["reachable_indices"])
            )
            new_turns += len(extra)
            total += len(joint)
            additional += len(joint & _ids(row["additional_indices"]))
            compounds += bool(joint)
        assert (new_turns, total, additional, compounds) == counts

    n20 = alternatives["N20", "tilt", "79"]
    assert n20["status"] == "witness"
    assert 1.998 < _quantity(n20["rmsd"]) < 2.0
    assert _ids(files["N20", "tilt"]["joint_indices"]) == set()
