"""Saved rigid search explanations in the PharmacophoreMT panel."""

from copy import deepcopy

from molsysviewer_pharmacophoremt.panels.pharmacophore import (
    PharmacophMTPharmacophorePanel as Panel,
)
from pharmacophoremt.screening import RigidPoseSearch
from phmt_test_support.absence_inputs import system
from tests.test_seeded_scoring import hydrophobic_query, ionic_case


def _detail(native):
    report = {
        "run_id": "readback",
        "work_item": {"work_key": "a", "source_key": "b", "occurrence_key": "c"},
        "status": native["status"],
        "attempts": {"started": 1, "committed": 1},
        "outcome": {
            "score_method": "seeded_hit@1",
            "ranking_score": native["ranking_score"],
            "native_result": native,
        },
    }
    return "\n".join(Panel._work_detail_lines(report))


def test_seeded_hit_is_distinct_from_coverage_and_exhaustive_enumeration():
    source, query = ionic_case(extra_optional=True)
    hit = RigidPoseSearch(query, search_method="seeded_hit", max_trials=6).evaluate(
        source
    )
    assert hit["search"]["enumeration_complete"] is False
    before = deepcopy(hit)
    text = _detail(hit)
    assert "Score 1 · seeded_hit@1" in text
    assert "Seed trials 6 of 6" in text
    assert "first match" in text and "All candidate seeds" not in text
    assert "Assigned sites 3 · coverage 0.75" in text
    assert "Site 0 · positive charge · atoms [0]" in text
    assert text.count(" nm") == 3
    assert hit == before


def test_a_zero_without_a_fit_has_no_site_assignment_or_coverage():
    source = system("CCC", [[0, 0, 0], [0.15, 0, 0], [0.30, 0, 0]])
    result = RigidPoseSearch(hydrophobic_query(), search_method="seeded_hit").evaluate(
        source
    )
    text = _detail(result)
    assert "Score 0" in text and "0 fitted" in text
    assert "All candidate seeds checked" in text and "No pose was fitted" in text
    assert "coverage is unavailable" in text and "Assigned sites" not in text


def test_a_fitted_negative_exposes_the_missing_constraint_and_limits_preview():
    source, query = ionic_case(extra_essential=True)
    result = RigidPoseSearch(query, search_method="seeded_hit").evaluate(source)
    text = _detail(result)
    assert "Score 0" in text and "coverage 0.75" in text
    assert "Missing essential sites · [3]" in text
    assert "No pose was fitted" not in text
    result["assignments"] *= 10
    preview = _detail(result)
    assert preview.count(" nm") == 20
    assert "first 20 assignments" in preview


def test_invalid_distance_does_not_hide_score_or_suggest_an_assignment():
    source, query = ionic_case()
    result = RigidPoseSearch(query, search_method="seeded_hit").evaluate(source)
    result["assignments"][1]["distance"] = {}
    text = _detail(result)
    assert "Score 1" in text and "details unavailable" in text
    assert " nm" not in text
    del result["search"]
    assert "Seed trials" not in _detail(result)
