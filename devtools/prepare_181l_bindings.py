"""Replay BindingMT's December 3 preparation and storage recipes, without docking.

Run with the pinned BindingMT checkout and its docking_comparison_2026-12-03
directory on PYTHONPATH. Only the original native results supply poses.
"""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import bindingmt as bmt

from devtools.annotate_181l_poses import _native_jobs, _original
from devtools.receive_181l_site_pilot import _require, _sha256
from pharmacophoremt import pyunitwizard as puw


def _prepare(cohort, output):
    # The provider's validation recipes use assertions and import Vina 1.2.7.
    # Keep both out of the annotation and filter readers.
    _require(__debug__, "The BindingMT recipes require Python assertions")
    from run_comparison import HERE, load_prepared
    from run_pair import save_poses

    with TemporaryDirectory() as directory:
        work = Path(directory)
        path, admission, entries = _original(HERE, work)
        _require(
            _sha256(HERE / "prescription.json") == admission["prescription_sha256"],
            "Unexpected BindingMT recipe",
        )
        _, ligands, receptors, _, _ = load_prepared(
            cohort / "bindingmt-181l-site-ensemble-0.1.zip",
            HERE.parents[1] / "free_energy_lysozyme_2026-12-02/inputs.zip",
        )
        snapshots = {}
        poses = 0
        with bmt.h5bdm.read(path) as study:
            for job, record, _, _ in _native_jobs(study, work, admission, entries):
                if job["ligand"] != "benzene":
                    continue
                key = job["id"]
                result = bmt.DockingResult.from_dict(record)
                _require(result.to_dict() == record, "Native result changed")
                target = work / f"{key}.h5bdm"
                save_poses(
                    target, result, receptors[job["occurrence_id"]], ligands["benzene"]
                )
                snapshots[key] = target
                poses += len(result)
        _require(len(snapshots) == 14 and poses == 29, "Incomplete benzene cohort")
        bmt.h5bdm.write_docking_study(output, snapshots=snapshots)
    print(
        f"Saved {poses} poses across {len(snapshots)} jobs, SHA-256 {_sha256(output)}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cohort", type=Path, help="Received 181L 0.1 cohort directory")
    parser.add_argument("output", type=Path, help="New companion H5BDM file")
    args = parser.parse_args()
    with puw.context(standard_units=["nm", "ps"]):
        _prepare(args.cohort, args.output)
