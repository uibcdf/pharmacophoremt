"""Replay independent coordinate probes and materialize FKBP12 representatives.

The two runs are fixed to q2 and qA for geometry, k2 and kA for kinetics.
ATLAS coordinates and per-frame derivatives remain with the licensed inputs.
"""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
from scipy.spatial.distance import cdist
from scipy.spatial.transform import Rotation

from devtools.fkbp12_ensemble import _ATLAS, _native, _sha


def _same_units(root):
    maxima = {}
    for paths, filename in [
        *((("q2", "qA"), key) for key in ("ensemble", "R1", "R2", "R3")),
        (("k2", "kA"), "assignments"),
    ]:
        a, b = (root / p / f"{filename}.npz" for p in paths)
        with np.load(a) as x, np.load(b) as y:
            if set(x.files) != set(y.files):
                raise ValueError("Different recorded arrays")
            largest = 0.0
            for field in x.files:
                u, v = x[field], y[field]
                if u.dtype.kind == "f":
                    np.testing.assert_allclose(u, v, rtol=0, atol=1e-9)
                    largest = max(largest, float(abs(u - v).max()))
                else:
                    np.testing.assert_array_equal(u, v)
            maxima[filename] = largest
    return maxima


def _check_frame(x, reference, indices, record, i):
    anchors = indices["anchors"]
    a, b = x[anchors], reference[anchors]
    rot, _ = Rotation.align_vectors(b - b.mean(axis=0), a - a.mean(axis=0))
    coords = rot.apply(x - a.mean(axis=0)) + b.mean(axis=0)
    np.testing.assert_allclose(coords[anchors], record["protein"][i], rtol=0, atol=2e-6)
    targets = []
    for d, h in indices["pairs"]:
        v = coords[h] - coords[d]
        targets.append(coords[d] + 0.30 * v / np.linalg.norm(v))
    distances = cdist(targets, coords[indices["heavy"]])
    np.testing.assert_array_equal(
        indices["heavy"][distances.argmin(axis=1)], record["nearest"][i]
    )
    np.testing.assert_allclose(
        distances.min(axis=1) - 0.12, record["margins"][i], rtol=0, atol=2e-6
    )
    error = float(abs(targets - record["targets"][i]).max())
    if error > 2e-6:
        raise ValueError("Donor projection mismatch")
    return error


def _verify(root, out, folder):
    import gemmi
    import mdtraj

    source = root / "q2"
    meta = json.loads((root / "k2" / "kinetics.json").read_text())
    mapping = {
        k: np.asarray(v)
        for k, v in json.loads((source / "mapping.json").read_text()).items()
    }
    with np.load(source / "elastic.zip") as saved:
        params = json.loads(saved["metadata"].item())["parameters"]
    proposals = params["proposals"]
    for i, p in enumerate(proposals):
        if (
            p["status"] != "retained"
            or p["structure_index"] != i + 1
            or p["draw_index"] != i
        ):
            raise ValueError("Reordered or compressed ensemble")
        np.testing.assert_equal(
            params["relative_coefficients"][i],
            meta["pharmacophore"]["elastic"][i + 1]["coefficients"],
        )
    archive = root / "input" / "2ppp_A.zip"
    if _sha(archive) != _ATLAS:
        raise ValueError("Changed input archive")
    reps = {
        r["structure_index"]: r["label"]
        for r in meta["pharmacophore"]["representatives"]
    }
    errors = []
    with ZipFile(archive) as z:
        pdb = z.extract("2ppp_A.pdb", folder)
        chain = gemmi.read_structure(pdb)[0][0]
        ordered = [(r, a) for r in chain for a in r]
        np.testing.assert_array_equal(
            [[str(r.seqid.num), r.name, a.name] for r, a in ordered], mapping["keys"]
        )
        reference = np.array([a.pos.tolist() for r, a in ordered]) / 10
        for n in (1, 2, 3):
            trajectory = z.extract(f"2ppp_A_prod_R{n}_fit.xtc", folder)
            with (
                mdtraj.formats.XTCTrajectoryFile(trajectory) as f,
                np.load(source / f"R{n}.npz") as data,
            ):
                for j in sorted({1, 10000} | (set(reps) if n == 1 else set())):
                    f.seek(j)
                    xyz, ps, step, _ = f.read(1)
                    if (
                        ps[0] != data["time_ps"][j - 1]
                        or step[0] != data["step"][j - 1]
                    ):
                        raise ValueError("Timing mismatch")
                    coords = xyz[0].astype(float)
                    errors.append(_check_frame(coords, reference, mapping, data, j - 1))
                    if n == 1 and j in reps:
                        _native(coords, mapping, j, out / f"R1-class-{reps[j]}.json")
    return dict(
        n_probes=len(errors),
        max_target_error_nm=max(errors),
        native_representatives=len(reps),
        unit_max_delta=_same_units(root),
    )


if __name__ == "__main__":
    import ackredit

    import pharmacophoremt as phmt

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    args = p.parse_args()
    out = args.root / "probes"
    out.mkdir()
    with (
        TemporaryDirectory() as tmp,
        ackredit.session("Independent 2PPP probes"),
        ackredit.capture("R1 representatives") as report,
        phmt.attribution(),
    ):
        details = _verify(args.root, out, Path(tmp))
    (out / "attribution.json").write_text(report.attribution.to_json())
    print(json.dumps(details, indent=2))
