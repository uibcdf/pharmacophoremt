"""Check the two FKBP runs, verify the label replay and save observed models."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
from scipy.spatial.distance import cdist

from devtools.fkbp12_ensemble import _native, _sha
from devtools.fkbp_directions import _INPUTS
from devtools.fkbp_transfer import _load
from devtools.verify_fkbp12_ensemble import _check_frame


def _compare(a, b):
    if type(a) is not type(b):
        raise ValueError("Decision types changed")
    if isinstance(a, dict):
        if a.keys() != b.keys():
            raise ValueError("Different keys")
        return max((_compare(a[k], b[k]) for k in a), default=0.0)
    if isinstance(a, list):
        return max((_compare(x, y) for x, y in zip(a, b, strict=True)), default=0.0)
    if isinstance(a, float):
        if not abs(a - b) < 1e-9:
            raise ValueError("Floating point check failed")
        return abs(a - b)
    if a != b:
        raise ValueError("Different decisions")
    return 0.0


def _verify_units(work):
    largest = 0.0
    n = 0
    for stage in ("", "-kin"):
        a, b = [work / (u + stage) for u in ("nm", "ang")]
        paths = {path.relative_to(a) for path in a.rglob("*.npz")}
        if paths != {path.relative_to(b) for path in b.rglob("*.npz")}:
            raise ValueError("Missing arrays")
        for name in sorted(paths):
            x, y = (_load(d / name) for d in (a, b))
            if set(x) != set(y):
                raise ValueError("Changed inventory")
            for k, u in x.items():
                n += 1
                if u.dtype.kind == "f":
                    np.testing.assert_allclose(u, y[k], rtol=0, atol=1e-9)
                    diff = np.abs(u - y[k])
                    largest = max(
                        largest, float(diff[np.isfinite(diff)].max(initial=0.0))
                    )
                else:
                    np.testing.assert_array_equal(u, y[k])
    results = [
        json.loads((work / d / "results.json").read_text())
        for d in ("nm-kin", "ang-kin")
    ]
    return dict(
        arrays=n, max_array_difference=largest, max_report_difference=_compare(*results)
    )


def _replay(data, kin, summary):
    with np.load(kin / "models.npz") as models, np.load(kin / "labels.npz") as labels:
        for i, stats in enumerate(summary["groups"]["reports"]):
            with np.load(data / f"R{i + 1}.npz") as row:
                x = np.hstack(
                    (
                        row["targets"].reshape(-1, 9),
                        row["margins"],
                        row["directions"].reshape(-1, 9) * 0.1,
                    )
                )
            y = cdist(x, models["directional"]).argmin(axis=1)
            np.testing.assert_array_equal(y, labels["directional"][i])
            for lag, result in stats.items():
                k = int(lag)
                count = np.bincount(y[:-k] * 4 + y[k:], minlength=16)
                np.testing.assert_array_equal(count.reshape(4, 4), result["counts"])


def _export(inputs, entry, data, record, out):
    import gemmi
    import mdtraj

    if _sha(inputs) != _INPUTS[entry][0]:
        raise ValueError("Unexpected ATLAS archive")
    mapping = {
        key: np.asarray(x)
        for key, x in json.loads((data / "mapping.json").read_text()).items()
    }
    obs = _load(data / "R1.npz")
    errors = []
    with TemporaryDirectory() as tmp, ZipFile(inputs) as archive:
        path = archive.extract(f"{entry}.pdb", tmp)
        ref = (
            np.array(
                [a.pos.tolist() for r in gemmi.read_structure(path)[0][0] for a in r]
            )
            / 10
        )
        xtc = archive.extract(f"{entry}_prod_R1_fit.xtc", tmp)
        with mdtraj.formats.XTCTrajectoryFile(xtc) as f:
            for r in record["representatives"]:
                j = r["structure_index"]
                f.seek(j)
                x, t, step, _ = f.read(1)
                if t[0] != r["time_ps"] or step[0] != obs["step"][j - 1]:
                    raise ValueError("Misplaced representative")
                coords = x[0].astype(float)
                errors.append(_check_frame(coords, ref, mapping, obs, j - 1))
                _native(
                    coords,
                    mapping,
                    j,
                    out / f"{entry}-{r['label']}.json",
                    entry=entry[:4].upper(),
                )
    return dict(count=len(errors), max_error_nm=max(errors))


def _report(work, inputs, out):
    report = json.loads((work / "nm-kin/results.json").read_text())
    report["checks"] = _verify_units(work)
    for entry, folder in zip(_INPUTS, inputs, strict=True):
        data = work / "nm" / entry
        kin = work / "nm-kin" / entry
        record = report[entry]
        _replay(data, kin, record)
        record["native"] = _export(folder / (entry + ".zip"), entry, data, record, out)
        for block in record["elastic"].values():
            rows = block.pop("proposals")
            block["bond_failures"] = sum(r["max_bond_delta_nm"] > 0.03 for r in rows)
            block["clash_failures"] = sum(r["new_close_pairs"] > 0 for r in rows)
            block["reference_class"] = rows[0]["label"]
            worst = max(rows, key=lambda r: r["max_bond_delta_nm"])
            block["worst"] = dict(
                index=worst["index"],
                indices=worst["bond_indices"],
                delta_nm=worst["max_bond_delta_nm"],
            )
        # Retain full matrices in the licensed run and the decision statistics in Git.
        for series in record["groups"]["reports"]:
            for r in series.values():
                c = np.array(r.pop("counts"))
                r["origins"] = c.sum(axis=1).tolist()
    return report


if __name__ == "__main__":
    import ackredit

    import pharmacophoremt as phmt

    p = argparse.ArgumentParser(description=__doc__)
    for k in ("fkbp12", "fkbp25", "work", "out"):
        p.add_argument(k, type=Path)
    args = p.parse_args()
    args.out.mkdir()
    with (
        ackredit.session("Mapped FKBP"),
        ackredit.capture("Observed representatives") as credits,
        phmt.attribution(),
    ):
        results = _report(args.work, [args.fkbp12, args.fkbp25], args.out)
    (args.out / "summary.json").write_text(
        json.dumps(results, sort_keys=True, indent=2, allow_nan=False) + "\n"
    )
    (args.out / "attribution.json").write_text(credits.attribution.to_json())
