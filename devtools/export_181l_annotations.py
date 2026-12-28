"""Write a review table from a checked 181L ledger in its original order."""

import argparse
import csv
import json
from pathlib import Path

from pharmacophoremt import pyunitwizard as puw


def _value(record, field, unit):
    quantity = puw.QuantityRecord.from_dict(record).to_quantity(field=field, unit=unit)
    return float(puw.get_value(quantity, to_unit=unit))


def _project(row):
    job, pose = row["job"], row["original_pose"]
    definition = pose["metadata"]["score_definitions"]["vina"]
    recovery = row["benzene_recovery"]
    if definition["unit"] != "kilocalorie / mole" or (
        recovery is not None
        and (job["ligand"] != "benzene" or recovery["unit"] != "angstrom")
    ):
        raise ValueError("Unexpected native score or recovery unit or ligand")
    result = dict(
        job_id=job["id"],
        pose_id=pose["pose_id"],
        native_rank=pose["rank"],
        ligand=job["ligand"],
        occurrence_id=job["occurrence_id"],
        block=job["block"],
        arms="|".join(job["arms"]),
        seed=job["seed"],
        vina_kcal_mol=pose["scores"]["vina"],
        benzene_symmetry_rmsd_angstrom=recovery["rmsd"]
        if recovery is not None
        else None,
        entry=row["entry"],
        structure_index=None,
        status="unassessed",
        reason=row["reason"],
        coverage=None,
        center_distance_nm=None,
        axis_angle_deg=None,
        missing_sites=None,
        exclusion_clashes=None,
    )
    if annotation := row["annotation"]:
        decision = annotation["decision"]
        result.update(
            structure_index=annotation["binding"]["structure_index"],
            status=decision["status"],
            coverage=decision["fit_value"],
            center_distance_nm=_value(
                decision["center_distance"], "center_distance", "nm"
            ),
            axis_angle_deg=_value(decision["axis_angle"], "axis_angle", "degree"),
            missing_sites=json.dumps(decision["missing_essential_sites"]),
            exclusion_clashes=len(decision["excluded_volume_clashes"]),
        )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("output", type=Path, help="A new CSV file")
    args = parser.parse_args()
    rows = [
        _project(json.loads(line)) for line in args.ledger.read_bytes().splitlines()
    ]
    if len(rows) != 70 or len({(r["job_id"], r["pose_id"]) for r in rows}) != 70:
        raise ValueError("Expected 70 distinct poses")
    with args.output.open("x", newline="", encoding="utf-8") as stream:
        table = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        table.writeheader()
        table.writerows(rows)


if __name__ == "__main__":
    main()
