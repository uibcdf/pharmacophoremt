"""Reopen the #219 archives and independently check the selected donor."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy.spatial.distance import cdist

from devtools.fkbp12_ensemble import _coordinates
from devtools.fkbp_elastic_targets import _TYR, _freeze, _materialize


def _rotation(coords, reference, anchors):
    from scipy.spatial.transform import Rotation

    x = coords[anchors].mean(axis=0)
    y = reference[anchors].mean(axis=0)
    transform, _ = Rotation.align_vectors(reference[anchors] - y, coords[anchors] - x)
    return transform, x, y


def _probe(xyz, ref, mapping):
    a, h = xyz[mapping["pairs"][_TYR]]
    unit = h - a
    tip = a + 0.30 * unit / np.linalg.norm(unit)
    heavy = mapping["heavy"]
    d = cdist(tip[None], xyz[heavy])[0]
    nearest = int(d.argmin())
    transform, x, y = _rotation(xyz, ref, mapping["anchors"])
    return transform.apply(tip - x) + y, float(d[nearest] - 0.12), int(heavy[nearest])


def _compare(xyz, ref, mapping, row):
    if row.get("reason") == "donor_length":
        distances = cdist(
            xyz[mapping["pairs"][:, 0]], xyz[mapping["pairs"][:, 1]]
        ).diagonal()
        assert np.any((distances <= 0.07) | (distances >= 0.14))
        return 0
    tip, margin, nearest = _probe(xyz, ref, mapping)
    observed = np.r_[tip, margin]
    expected = np.r_[row["tip_nm"], row["clearance_nm"]]
    np.testing.assert_allclose(expected, observed, atol=1e-8, rtol=0)
    if nearest != row["nearest"]:
        raise ValueError("Limiting heavy atom changed")
    return float(np.max(abs(expected - observed)))


def _tip_parts(xyz, ref, mapping):
    transform, x, y = _rotation(xyz, ref, mapping["anchors"])
    a, h = xyz[mapping["pairs"][_TYR]]
    return transform.apply(a - x) + y, transform.apply((h - a) / np.linalg.norm(h - a))


def _stats(draws, stage, destination):
    rows = [row.get(stage) for row in draws]
    measured = [row for row in rows if row and row["assessed"]]
    guided = rows[0]
    return dict(
        requested=len(rows),
        assessed=len(measured),
        clear=sum(row["clearance_nm"] > 0 for row in measured),
        destination=sum(row["label"] == destination for row in measured),
        reproduced=sum(row["reproduced"] for row in measured),
        passed=sum(row["reproduced"] and row["structural"] for row in measured),
        structurally_admissible=sum(row["structural"] for row in measured),
        guided=guided,
        observations=[
            None
            if row is None
            else {key: value for key, value in row.items() if key != "inspection"}
            for row in rows
        ],
        controls_max_signed_nm=max(
            (row["signed_nm"] for row in rows[1:] if row and row["assessed"]),
            default=None,
        ),
        guided_signed_rank=None
        if not guided or not guided["assessed"]
        else 1
        + sum(
            row is not None
            and row.get("signed_nm", -np.inf) > guided["signed_nm"] + 1e-9
            for row in rows[1:]
        ),
    )


def _verify(transfer, original, run, report):
    import elastnetmt as enm

    frozen = _freeze(transfer, "nm")
    result = {}
    for entry, data in report.items():
        if data is None:
            assert frozen[entry] is None
            result[entry] = None
            continue
        assert data["target"] == frozen[entry]
        with TemporaryDirectory() as scratch:
            _, ref, mapping, _, observed = _materialize(
                transfer, original, Path(scratch) / entry, entry, frozen[entry]
            )
        old, new = (_tip_parts(x, ref, mapping) for x in observed)
        shift = new[0] - old[0]
        angle = float(np.rad2deg(np.arccos(np.clip(new[1] @ old[1], -1, 1))))
        b = np.array([_probe(x, ref, mapping)[0] for x in observed])
        np.testing.assert_allclose(
            b[1] - b[0], shift + 0.30 * (new[1] - old[1]), atol=1e-10, rtol=0
        )
        measured = {
            "frozen": data["target"],
            "fit": data["response"],
            "weights": data["weights"][0],
            "donor_displacement_nm": float(np.linalg.norm(shift)),
            "donor_axis_angle_degrees": angle,
            "relaxed_parent": data["relaxed_parent"],
            "witnesses": data["mapping"],
            "amplitudes": {},
        }
        destination = frozen[entry]["classes"][1]
        n = 0
        discrepancies = []
        cases = [("probes", data["signed_probes"])]
        for amplitude, stages in data["groups"].items():
            cases.append((amplitude, stages["unrefined"]))
            measured["amplitudes"][amplitude] = dict(
                proposal=_stats(stages["unrefined"], "proposal", destination)
            )
            if "relaxed" in stages:
                cases.append((amplitude + "-relaxed", stages["relaxed"]))
                counted = _stats(stages["relaxed"], "final", destination)
                counted["relaxation"] = [row["relaxation"] for row in stages["relaxed"]]
                forces = [
                    row["report"]["force_rms_kJ_mol_nm"]
                    for row in counted["relaxation"]
                    if "force_rms_kJ_mol_nm" in row.get("report", {})
                ]
                counted["force_range_kJ_mol_nm"] = (
                    [min(forces), max(forces)] if forces else None
                )
                measured["amplitudes"][amplitude]["final"] = counted
                parent = measured["relaxed_parent"].get("endpoints")
                guided = counted["guided"]
                measured["worth_following"] = bool(
                    guided
                    and guided.get("reproduced")
                    and guided["structural"]
                    and parent
                    and not parent.get("reproduced")
                    and counted["passed"] <= 2
                    and counted["relaxation"][0]["status"] == "measured"
                )
        for tag, records in cases:
            path = run / entry / f"{tag}.zip"
            obj = enm.SampledConformations.load(path)
            parts = (obj.proposal_coordinates_nm, _coordinates(obj.molecular_system))
            for child in records:
                draw = child["draw"]
                if draw["status"] != "retained":
                    continue
                idx = draw["structure_index"]
                for name, coords in zip(("proposal", "final"), parts, strict=True):
                    discrepancies.append(
                        _compare(coords[idx], ref, mapping, child[name])
                    )
                    n += 1
        if data["relaxed_parent"]["status"] == "measured":
            x = np.load(run / entry / "relaxed-parent.npy")
            discrepancies.append(
                _compare(x, ref, mapping, data["relaxed_parent"]["endpoints"])
            )
            n += 1
        measured["readback"] = {
            "endpoints": n,
            "largest_difference_nm": max(discrepancies, default=0.0),
        }
        result[entry] = measured
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("transfer", "original", "run", "output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    results = _verify(
        args.transfer,
        args.original,
        args.run,
        json.loads((args.run / "report.json").read_text()),
    )
    with args.output.open("x") as stream:
        print(json.dumps(results, indent=2, allow_nan=False), file=stream)
