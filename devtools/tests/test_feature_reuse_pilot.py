import json
from copy import deepcopy

import pytest

from devtools import feature_reuse_pilot as pilot


@pytest.fixture
def pair():
    raw = pilot._PLAN.read_bytes()
    plan = json.loads(raw)
    binding = pilot._binding(
        plan,
        raw,
        [dict(cid=row["cid"], **row["snapshot"]) for row in plan["source_records"]],
    )
    queries = []
    for index, request in enumerate(binding["queries"]):
        placement = {
            "complete": True,
            "n_fits": 1,
            "accepted_placements": [{}] if index else [],
        }
        evaluations = (
            [
                {
                    "native_result": {"status": "matched"},
                    "score_method": "checked_pose_coverage@1",
                    "ranking_score": 1.0,
                }
            ]
            if index
            else []
        )
        queries.append(
            {
                **request,
                "native": {
                    "proposals": {"complete": True, "correspondences": [[], []]},
                    "placement_report": placement,
                    "native_evaluations": evaluations,
                },
            }
        )
    common = {
        "schema": pilot._ARM_SCHEMA,
        "binding": binding,
        "queries": queries,
        "references": {},
        "runtime": {},
    }
    fresh = dict(deepcopy(common), pid=1, arm="fresh", outer_source_extractions=2)
    reused = dict(deepcopy(common), pid=2, arm="reused", outer_source_extractions=1)
    return plan, binding, fresh, reused


def test_complete_pair_keeps_prefix_omissions_and_unscored_query(pair):
    result = pilot._compare(*pair)
    caffeine, aspirin = result["queries"]
    assert result["native_evidence_equal"] and result["timed_samples"] == 0
    assert result["outer_source_extractions"] == {"fresh": 2, "reused": 1}
    assert caffeine["omitted_mappings"] == 1 and caffeine["checked_poses"] == []
    assert aspirin["checked_poses"][0]["score"] == 1.0


@pytest.mark.parametrize(
    "change, message",
    [
        ("different_score_encoding", "arms differ in queries"),
        ("missing_query", "missing or reordered queries"),
        ("same_process", "separate processes"),
        ("incomplete_proposals", "Incomplete native work"),
        ("no_positive_fit", "did not produce a matched checked pose"),
    ],
)
def test_refuse_inadmissible_pilot_pair(pair, change, message):
    _, _, fresh, reused = pair
    if change == "different_score_encoding":
        reused["queries"][1]["native"]["native_evaluations"][0]["ranking_score"] = 1
    elif change == "missing_query":
        reused["queries"].pop()
    elif change == "same_process":
        reused["pid"] = fresh["pid"]
    elif change == "incomplete_proposals":
        for arm in (fresh, reused):
            arm["queries"][0]["native"]["proposals"]["complete"] = False
    else:
        for arm in (fresh, reused):
            arm["queries"][1]["native"]["native_evaluations"][0]["native_result"][
                "status"
            ] = "not_matched"
    with pytest.raises(ValueError, match=message):
        pilot._compare(*pair)
