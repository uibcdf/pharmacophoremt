"""Freeze a second set of replica controls for the FKBP target comparison."""

import argparse
import json
from pathlib import Path

from devtools.fkbp12_ensemble import _sha
from devtools.fkbp_coupled_motion import _verify_manifest
from devtools.fkbp_local_calibration import _write
from devtools.fkbp_protection_ablation import _RESERVE
from devtools.fkbp_protection_reserve import _draw
from devtools.fkbp_recurrence import _check_inputs

_ABLATION = "de9f242718dc5022c26b71d3ecd0a0c8fc12382d85c85d7010209625cf0ee827"


def _freeze(transfer, original, ablation, out):
    _check_inputs(transfer)
    _verify_manifest(ablation, digest=_ABLATION)
    previous = ablation / "reserve" / "reserve.json"
    if _sha(previous) != _RESERVE:
        raise ValueError("Changed previous reserve selection")
    out.mkdir()
    results = {}
    coordinates = {}
    for division, record in json.loads(previous.read_text()).items():
        entry, replica = division.split("-R")
        excluded = [row["indices"][0] - 1 for row in record["cases"].values()]
        result = _draw(transfer, original, entry, int(replica), out, excluded=excluded)
        if len(result["cases"]) != 2:
            raise ValueError(f"{division} does not have two new control pairs")
        results[division] = result
        name = f"{division}.npz"
        coordinates[name] = _sha(out / name)
        print(division, result["eligible"], flush=True)
    _write(out, "reserve.json", results)
    _write(
        out,
        "inputs.json",
        dict(
            previous_manifest_sha256=_ABLATION,
            previous_selection_sha256=_RESERVE,
            selection_sha256=_sha(out / "reserve.json"),
            coordinates=coordinates,
        ),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("transfer", "original", "ablation", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    _freeze(args.transfer, args.original, args.ablation, args.output)
