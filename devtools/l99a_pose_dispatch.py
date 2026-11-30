"""Dispatch a compound's placed poses with separate native time budgets."""

from math import isfinite
from time import perf_counter


def dispatch_poses(
    poses, assignments, evaluate_pose, *, wall_seconds, clock=perf_counter
):
    """Keep completed calls, including an in-flight call crossing its limit."""
    if not isfinite(wall_seconds) or wall_seconds <= 0:
        raise ValueError("The native dispatch limit must be positive and finite")
    if (
        not poses
        or set(assignments) != {"static", "ensemble"}
        or any(len(slots) != len(poses) for slots in assignments.values())
    ):
        raise ValueError("Both arms must assign one query to every placed pose")

    decisions = {arm: [] for arm in assignments}
    elapsed = dict.fromkeys(assignments, 0.0)
    for index, pose in enumerate(poses):
        if all(seconds >= wall_seconds for seconds in elapsed.values()):
            break
        for arm, slots in assignments.items():
            if elapsed[arm] >= wall_seconds:
                continue
            slot = slots[index]
            started = clock()
            outcome = evaluate_pose(arm, slot, pose, index)
            elapsed[arm] += clock() - started
            decisions[arm].append(
                dict(pose_structure_index=index, query_slot=slot, **outcome)
            )
    return decisions, elapsed
