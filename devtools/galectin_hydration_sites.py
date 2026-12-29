"""Fit two Gal3 hydration maps in #204 before reading any path labels."""

import argparse
import json
from importlib.metadata import version
from pathlib import Path

import ackredit
import molsysmt as msm
import numpy as np
from molsysmt.native import Structures
from openmm import app, unit
from scipy.ndimage import gaussian_filter, maximum_filter
from scipy.spatial.distance import cdist, pdist, squareform

import pharmacophoremt as phmt
from devtools.galectin_contact_series import _INDICES, _SPLIT, _digest, _load
from devtools.galectin_water_paths import _LIGAND, _OXYGENS, _keys, _nm, _require
from pharmacophoremt import pyunitwizard as puw

_TRACE = "fbedab66f9c47ed4d8aa80e88028c60911ea3eb7b38c9e574e2c8df02ba81195"
_CONTACTS = "0b23dfa619394a465c7acba8f98b2a365870e30504e93f5c67824b4fcb8874cb"
_LABELS = (
    Path(__file__).resolve().parents[1]
    / "devguide/evidence/galectin_contact_series_20261228.json"
)
_RADII = (0.10, 0.12, 0.14)
_EVENT = 29
_O = 19261


def _images(xyz, box, origin):
    # O determines the image of the whole three-site water, including both H.
    cart = Structures(
        coordinates=puw.quantity(xyz[:, _OXYGENS], "nm"), box=puw.quantity(box, "nm")
    )
    wrapped = msm.pbc.wrap_to_mic(
        cart, mic_origin=puw.quantity(origin, "nm"), compact=False
    )
    oxygen = _nm(msm.get(wrapped, coordinates=True))
    offsets = oxygen - xyz[:, _OXYGENS]
    lattice = np.rint(offsets @ np.linalg.inv(box)).astype(np.int32)
    np.testing.assert_allclose(lattice @ box, offsets, atol=1e-10, rtol=0)
    whole = xyz.copy()
    whole[:, 2275:] += np.repeat(lattice @ box, 3, axis=1)
    np.testing.assert_allclose(whole[:, _OXYGENS], oxygen, atol=1e-10, rtol=0)
    return whole, lattice


def _aligned(root, sample):
    _require(_digest(sample / "trace.npz") == _TRACE, "Not the original interval")
    source, xyz, box = _load(root, sample)
    ref = (
        app.PDBFile(str(root / "solvated_system.pdb"))
        .getPositions(asNumpy=True)
        .value_in_unit(unit.nanometer)
    )
    keys = _keys(source)
    heavy = [i for i in _LIGAND if keys[i][2] != "H"]
    ca = [i for i, (name, _, _) in enumerate(keys[:2230]) if name == "CA"]
    local = [
        i for i in ca if keys[i][1] + 113 in (144, 158, 160, 165, 174, 181, 184, 186)
    ]
    _require((len(local), len(ca), len(heavy)) == (8, 138, 23), "Different reference")
    ligand = np.round(ref[heavy], 6)
    origin = ligand.mean(axis=0)
    whole, shifts = _images(xyz, box, origin)
    # All waters shifted in a control copy. Test reconstruction before fitting.
    moved = xyz.copy()
    moved[:, 2275:] += box[:, :1]
    recovered, other = _images(moved, box, origin)
    np.testing.assert_array_equal(other, shifts - [1, 0, 0])
    np.testing.assert_allclose(recovered, whole, atol=1e-10, rtol=0)
    positions = {}
    fits = {}
    for name, selection in [("local", local), ("all", ca)]:
        coords = Structures(
            coordinates=puw.quantity(np.concatenate((ref[None], whole)), "nm")
        )
        fitted = msm.structure.least_rmsd_fit(
            coords,
            selection_fit=selection,
            reference_structure_index=0,
            use_gpu=False,
            parallel=False,
            num_threads=1,
            precision="double",
        )
        aligned = _nm(msm.get(fitted, coordinates=True))[1:]
        _require(
            aligned.shape == xyz.shape and np.isfinite(aligned).all(),
            "Missing aligned frame",
        )
        fits[name] = []
        for ids in (selection, heavy):
            residual = aligned[:, ids] - ref[ids]
            rmsd = np.sqrt(np.mean(np.sum(residual**2, axis=2), axis=1))
            fits[name].append(np.round(rmsd, 7).tolist())
        positions[name] = np.round(aligned[:, _OXYGENS], 6)
    return ligand, positions, shifts, fits


def _peaks(points, origin, step):
    # Index zero in the physical lattice is centered on the reference centroid.
    bins = np.floor((points - origin) / step + 0.5).astype(int)
    margin = int(np.ceil(4 * 0.06 / step)) + 2
    low = bins.min(axis=0) - margin
    counts = np.zeros(bins.max(axis=0) + margin + 1 - low, dtype=float)
    np.add.at(counts, tuple((bins - low).T), 1)
    density = gaussian_filter(counts, sigma=0.06 / step, mode="constant", truncate=4)
    peaks = np.argwhere(
        (density > 0) & (density == maximum_filter(density, size=3, mode="constant"))
    )
    rank = np.argsort(-density[tuple(peaks.T)], kind="stable")
    return np.round(origin + (peaks[rank] + low) * step, 9)


def _medoids(points, diameter):
    distances = squareform(pdist(points))
    result = msm.structure.get_distance_clusters(
        puw.quantity(distances, "nm"),
        cutoff_distance=puw.quantity(diameter, "nm"),
        method="complete_linkage",
        representative="medoid",
        max_work=1500**3,
    )
    order = np.argsort(-np.diff(result["cluster_offsets"]), kind="stable")
    return points[result["representative_indices"][order]]


def _select(candidates, ligand, points, ids):
    centers, stats = [], []
    for center in candidates:
        if np.linalg.norm(ligand - center, axis=1).min() > 0.45:
            continue
        distances = np.linalg.norm(points - center, axis=1)
        within = distances <= 0.12
        support = np.unique(ids[within])
        if len(support) < 5 or any(np.linalg.norm(c - center) < 0.20 for c in centers):
            continue
        centers.append(center)
        stats.append(
            dict(
                fit_frames=support.tolist(),
                rms_nm=round(float(np.sqrt(np.mean(distances[within] ** 2))), 7),
            )
        )
    return np.array(centers).reshape(-1, 3), stats


def _fit_maps(ligand, fitting):
    _require(
        fitting.shape == (_SPLIT, len(_OXYGENS), 3) and np.isfinite(fitting).all(),
        "Use complete fitting subset",
    )
    pocket = np.array([cdist(frame, ligand).min(axis=1) <= 0.45 for frame in fitting])
    frames = np.nonzero(pocket)[0]
    _require(0 < len(frames) <= 1500, "Check fitting population")
    points = fitting[pocket]
    maps = {}
    for spacing in (0.05, 0.075):
        candidates = _peaks(points, ligand.mean(axis=0), spacing)
        maps[f"grid_{spacing}"] = _select(candidates, ligand, points, frames)
    for diameter in (0.20, 0.24):
        candidates = _medoids(points, diameter)
        maps[f"cluster_{diameter}"] = _select(candidates, ligand, points, frames)
    return maps


def _assign(distances, radius):
    """Keep all hits. A conflicted center cannot contribute a negative."""
    hits = distances <= radius
    crowded = hits.sum(axis=0) > 1
    conflict = (hits.sum(axis=1) > 1) | hits[:, crowded].any(axis=1)
    waters = []
    for row, ambiguous in zip(hits, conflict, strict=True):
        indices = np.flatnonzero(row)
        waters.append(
            None if ambiguous else int(_OXYGENS[indices[0]]) if len(indices) else -1
        )
    return waters, hits


def _classify(frames, target):
    baseline = frames[_EVENT]
    if target not in baseline:
        return None, []
    site = baseline.index(target)
    labels = []
    for frame in frames[_EVENT : _EVENT + 4]:
        value = frame[site]
        labels.append(
            "ambiguous"
            if value is None
            else "empty"
            if value == -1
            else "same"
            if value == target
            else "other"
        )
    return site, labels


def _assign_maps(maps, positions, pocket):
    results = {}
    for tag, (centers, stats) in maps.items():
        trials = {}
        distances = [cdist(centers, x) for x in positions]
        for radius in _RADII:
            frames, unassigned, conflicts = [], [], []
            for i, d in enumerate(distances):
                codes, hits = _assign(d, radius)
                frames.append(codes)
                unassigned.append(int(np.count_nonzero(pocket[i] & ~hits.any(axis=0))))
                for j, code in enumerate(codes):
                    if code is None:
                        conflicts.append([i, j, _OXYGENS[hits[j]].tolist()])
            anchor, event = _classify(frames, _O)
            status = (
                "assigned"
                if anchor is not None
                else "ambiguous"
                if any(i == _EVENT and _O in ids for i, _, ids in conflicts)
                else "unassigned"
            )
            trials[str(radius)] = dict(
                frames=frames,
                unassigned=unassigned,
                conflicts=conflicts,
                anchor=anchor,
                anchor_status=status,
                event=event,
            )
        results[tag] = dict(centers_nm=centers.tolist(), stats=stats, trials=trials)
    return results


def _through(paths):
    waters = {2: set(), 3: set()}
    for path in paths:
        for donor, _, acceptor in path:
            waters[len(path)].update(a for a in (donor, acceptor) if a >= 2275)
    return waters


def _support(frames, contacts):
    rows = []
    for j in range(len(frames[0])):
        known = [i for i in _INDICES[_SPLIT:] if frames[i][j] is not None]
        occupied = [i for i in known if frames[i][j] >= 0]
        one, two = [
            {i for i in occupied if frames[i][j] in contacts[i][order]}
            for order in (2, 3)
        ]
        rows.append([len(known), len(occupied), len(one), len(two), len(one | two)])
    return rows


def _run(root, sample):
    ligand, positions, shifts, fits = _aligned(root, sample)
    maps = {name: _fit_maps(ligand, xyz[:_SPLIT]) for name, xyz in positions.items()}
    result, portable = {}, dict(ligand_nm=ligand)
    for name, xyz in positions.items():
        distances = np.array([cdist(frame, ligand).min(axis=1) for frame in xyz])
        pocket = distances <= 0.45
        assigned = _assign_maps(maps[name], xyz, pocket)
        idx = int(np.flatnonzero(_OXYGENS == _O).item())
        target = xyz[_EVENT, idx]
        delta = np.linalg.norm(xyz - target, axis=2)
        result[name] = dict(
            rmsd_nm=fits[name],
            pocket_counts=pocket.sum(axis=1).tolist(),
            event_sphere=[_OXYGENS[d <= 0.12].tolist() for d in delta],
            displacement_nm=np.round(delta[:, idx], 7).tolist(),
            maps=assigned,
        )
        # The triangle inequality protects every possible assignment.
        keep = (
            (distances <= 0.60)
            | (delta <= 0.12)
            | np.isin(_OXYGENS, [_O, 8926, 8929])[None]
        )
        i, j = np.nonzero(keep)
        portable[name] = np.column_stack(
            (i, _OXYGENS[j], np.rint(xyz[i, j] * 1e6), shifts[i, j])
        ).astype(np.int32)

    # Only now join the frozen results with the indexed paths from #203.
    _require(_digest(_LABELS) == _CONTACTS, "Different observation table")
    trace = json.loads(_LABELS.read_text())
    rows = trace["frames"]
    _require(
        [r["structure_index"] for r in rows] == _INDICES
        and [r["step"] for r in rows] == list(range(1000, 3001, 50))
        and trace["replica"] == "galectin-203-a",
        "Clock mismatch",
    )
    contacts = [_through(row["paths"]) for row in rows]
    for name, fit in result.items():
        for i, row in enumerate(rows):
            np.testing.assert_allclose(
                [r[i] for r in fit["rmsd_nm"]],
                row["rmsd_nm"][:2] if name == "local" else row["rmsd_nm"][2:],
                atol=1e-7,
                rtol=0,
            )
        for model in fit["maps"].values():
            for trial in model["trials"].values():
                trial["test_support"] = _support(trial["frames"], contacts)
    return (
        dict(
            case="galectin_hydration_sites_20261228",
            trace_sha256=_TRACE,
            contacts_sha256=_CONTACTS,
            time_ps=[r["time_ps"] for r in rows],
            first_reserved=_SPLIT,
            replica=trace["replica"],
            support_columns=["assessed", "occupied", "one", "two", "either"],
            fits=result,
        ),
        portable,
        shifts,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("inputs", "sample", "output"):
        parser.add_argument("--" + arg, required=True, type=Path)
    parser.add_argument("--unit", choices=("nm", "angstrom"), default="nm")
    args = parser.parse_args()
    units = [args.unit, "ps", "radians", "K", "kJ/mol", "kJ/mol/nm", "1/ps"]
    with (
        puw.context(standard_units=units),
        ackredit.session("Gal3 hydration sites"),
        ackredit.capture("Spatial comparison") as capture,
        phmt.attribution(),
    ):
        data, points, offsets = _run(args.inputs, args.sample)
    run = dict(
        unit=args.unit,
        driver_sha256=_digest(Path(__file__)),
        versions={
            p: version(p)
            for p in (
                "pharmacophoremt",
                "molsysmt",
                "openmm",
                "numpy",
                "scipy",
                "ackredit",
                "pyunitwizard",
            )
        },
        attribution=json.loads(capture.attribution.to_json()),
    )
    args.output.mkdir(parents=True, exist_ok=False)
    for filename, obj in (("sites", data), ("run", run)):
        (args.output / f"{filename}.json").write_text(
            json.dumps(obj, allow_nan=False, sort_keys=True) + "\n"
        )
    np.savez_compressed(args.output / "points.npz", **points)
    np.savez_compressed(args.output / "images.npz", offsets=offsets)
    for name, fit in data["fits"].items():
        print(name, "input observations", sum(fit["pocket_counts"][:_SPLIT]))
        for tag, model in fit["maps"].items():
            trial = model["trials"]["0.12"]
            print(
                tag,
                len(model["stats"]),
                trial["anchor_status"],
                trial["anchor"],
                trial["event"],
            )


if __name__ == "__main__":
    main()
