"""Generate matched elastic FKBP proposals using only isolated receptors."""

import argparse
from pathlib import Path

import numpy as np

from devtools.fkbp12_ensemble import _coordinates, _fit, _sha
from devtools.fkbp_coupled_motion import _regions, _residue
from devtools.fkbp_elastic_opening import _sample
from devtools.fkbp_local_calibration import _write
from devtools.fkbp_receptor_nomination import _isolated, _read, _select_slots, _template
from devtools.fkbp_rotamer_comparison import _Measure, _rotate, _system, _torsions
from devtools.fkbp_target_guidance import _search
from devtools.fkbp_transfer import _load

_GAP = 0.005
_MOVE = 0.025
_PROBE_NM = 0.02
_AMPLITUDES = (0.04, 0.08)
_TREATMENTS = ("unguided", "clearance")
_ARMS = _TREATMENTS + tuple(f"{name}_local" for name in _TREATMENTS)
_PARENT_SHA = "7b4745fa47a83090d64c3fd67071bd6ebce71c51df582aabf87643651bb71be7"


def _signed(axes):
    axes = np.asarray(axes, dtype=float)
    units = axes / np.linalg.norm(axes, axis=1, keepdims=True)
    return np.stack((units, -units), axis=1).reshape(-1, 3)


def _directions(probes):
    margins = [row.get("geometry", {}).get("clearance_nm") for row in probes[:6]]
    if len(margins) != 6 or any(value is None for value in margins):
        return None, None
    derivative = np.diff(np.asarray(margins).reshape(3, 2), axis=1).ravel() / (
        -2 * _PROBE_NM
    )
    norm = np.linalg.norm(derivative)
    if not np.isfinite(norm) or norm <= 1e-8:
        return None, derivative.tolist()
    u = derivative / norm
    v = np.cross(u, np.eye(3)[np.argmin(abs(u))])
    v /= np.linalg.norm(v)
    w = np.cross(u, v)
    return _signed([u, u + 0.5 * v, u - 0.5 * v, u + 0.5 * w]), derivative.tolist()


def _motion(xyz, aligned_parent, reference, mapping, blockers, geometry, baseline):
    o, h = mapping["pairs"][0]
    fit, origin, offset = _fit(
        xyz[None, mapping["anchors"]], reference[mapping["anchors"]]
    )
    aligned = ((xyz - origin) @ fit + offset)[0]
    u, v = (x[h] - x[o] for x in (aligned_parent, aligned))
    length = np.linalg.norm(u) * np.linalg.norm(v)
    angle = None
    if length > 0:
        cosine = np.dot(u, v) / length
        angle = float(np.rad2deg(np.arccos(cosine.clip(-1.0, 1.0))))
    result = dict(
        oxygen_shift_nm=float(np.linalg.norm(aligned[o] - aligned_parent[o])),
        axis_change_deg=angle,
        asp_centroid_shift_nm=float(
            np.linalg.norm((aligned[blockers] - aligned_parent[blockers]).mean(axis=0))
        ),
    )
    if geometry["status"] == "measured":
        result.update(
            tip_shift_nm=float(
                np.linalg.norm(np.asarray(geometry["tip_nm"]) - baseline["tip_nm"])
            ),
            clearance_gain_nm=geometry["clearance_nm"] - baseline["clearance_nm"],
        )
    return result


def _batch(network, coefficients, amplitude, folder, name, data, assess):
    if coefficients is None:
        return [
            dict(
                name=f"{name}-{i:02d}",
                status="undefined_direction",
                amplitude_nm=amplitude,
            )
            for i in range(8)
        ]
    samples, ledger = _sample(network, coefficients, amplitude, folder / f"{name}.zip")
    np.testing.assert_array_equal(
        samples.atom_indices, np.arange(data["parent"].shape[0])
    )
    raw = samples.proposal_coordinates_nm
    np.testing.assert_allclose(raw[0], data["parent"], atol=1e-12, rtol=0)
    rows = []
    for i, coefficient in enumerate(coefficients):
        spec = ledger[i]
        key = f"{name}-{i:02d}"
        row = dict(
            name=key,
            status=spec["status"],
            amplitude_nm=amplitude,
            coefficients=coefficient.tolist(),
            provider=spec,
        )
        if spec["status"] == "retained":
            xyz = raw[spec["structure_index"]]
            node = np.linalg.norm(xyz[data["ca"]] - data["parent"][data["ca"]], axis=1)
            np.testing.assert_allclose(
                np.sqrt(np.mean(node**2)), amplitude, atol=1e-8, rtol=0
            )
            row.update(assess(key, xyz))
        rows.append(row)
    return rows


def _nomination(rows):
    admissible = [
        row
        for row in rows
        if row.get("geometry", {}).get("structural")
        and row["motion"]["clearance_gain_nm"] >= _GAP
        and row["motion"]["tip_shift_nm"] >= _MOVE
    ]
    return max(
        admissible, key=lambda row: row["geometry"]["clearance_nm"], default=None
    )


def _slots(rows, goal=None):
    population = {
        row["name"]: row["geometry"]
        for row in rows
        if row.get("geometry", {}).get("structural")
        and row["geometry"]["clearance_nm"] >= _GAP
    }
    keys = (
        sorted(population, key=lambda key: -population[key]["clearance_nm"])
        if goal is None
        else population
    )
    ordered = {key: population[key] for key in keys}
    return [dict(candidate=k, **population[k]) for k in _select_slots(ordered, goal)]


def _completion(template, mapping, start, selected, coords, assess):
    if selected is None:
        return []
    key = selected["name"]
    origin = coords[key]
    source = _system(template, origin)
    groups, fixed, _, _ = _regions(source, mapping, {"nearest": [start["nearest"]]})
    quartets = [q for group in groups for q in group]
    holding = np.intersect1d(*fixed)
    angles = _torsions(source, quartets)
    goal = selected["geometry"]["tip_nm"]
    rows = []

    def evaluate(offsets):
        xyz = _coordinates(_rotate(source, quartets, angles + offsets, holding))[0]
        name = f"{key}-local-{len(rows):02d}"
        record = dict(
            name=name, origin=key, offsets_rad=offsets.tolist(), **assess(name, xyz)
        )
        rows.append(record)
        return record["geometry"]

    _search(evaluate, selected["geometry"], goal)
    if len(rows) != 24:
        raise ValueError("Changed local completion budget")
    return rows


def _generate(template, parent, reference, mapping, centers, start, folder):
    import elastnetmt as enm

    measure = _Measure(parent, reference, mapping, centers)
    baseline = measure(parent)
    if (baseline["nearest"], baseline["label"]) != (start["nearest"], start["label"]):
        raise ValueError("Changed parent geometry")
    np.testing.assert_allclose(
        baseline["clearance_nm"], start["clearance_nm"], atol=1e-10, rtol=0
    )
    asp = _residue(mapping, start["nearest"], "ASP")
    blockers = [asp[a] for a in ("CG", "OD1", "OD2")]
    anchors = mapping["anchors"]
    rotation, origin, offset = _fit(parent[None, anchors], reference[anchors])
    aligned_parent = ((parent - origin) @ rotation + offset)[0]
    coordinates = {}

    def assess(key, xyz):
        coordinates[key] = xyz
        geometry = measure(xyz)
        return dict(
            geometry=geometry,
            motion=_motion(
                xyz, aligned_parent, reference, mapping, blockers, geometry, baseline
            ),
        )

    source = _system(template, parent)
    network = enm.AnisotropicNetworkModel(
        source,
        selection='atom_name=="CA"',
        structure_index=0,
        cutoff="1.2 nm",
        pbc=False,
    )
    probes = _signed(np.vstack((np.eye(3), np.ones(3))))
    data = dict(parent=parent, ca=mapping["ca"])
    shared = _batch(network, probes, _PROBE_NM, folder, "probe", data, assess)
    guided, gradient = _directions(shared)
    coefficients = dict(
        unguided=_signed(np.random.default_rng(226).normal(size=(4, 3))),
        clearance=guided,
    )
    direct, local, ranked, nominees = {}, {}, {}, {}
    for arm, coeff in coefficients.items():
        extra = []
        for amp in _AMPLITUDES:
            name = f"{arm}-{int(amp * 100):02d}"
            extra.extend(_batch(network, coeff, amp, folder, name, data, assess))
        direct[arm] = extra
        population = shared + extra
        candidate = _nomination(population)
        nominees[arm] = None if candidate is None else candidate["name"]
        ranked[arm] = _slots(population)
        local[arm] = _completion(
            template, mapping, start, candidate, coordinates, assess
        )
        goal = None if candidate is None else candidate["geometry"]["tip_nm"]
        ranked[f"{arm}_local"] = _slots(local[arm], goal)

    np.savez_compressed(folder / "coordinates.npz", **coordinates)
    _write(
        folder,
        "populations.json",
        dict(
            baseline=baseline,
            shared=shared,
            direct=direct,
            local=local,
            gradient=gradient,
        ),
    )
    artifacts = {p.name: _sha(p) for p in sorted(folder.iterdir())}
    return dict(nominees=nominees, ranked=ranked, artifacts=artifacts)


def _receipt(source):
    full = _read(source)
    return dict(
        forecast_sha256=_sha(source),
        parent_sha256=full["parent_sha256"],
        cases={
            name: dict(
                nominees=r["nominees"],
                artifacts=r["artifacts"],
                slots={
                    arm: [
                        {k: spot[k] for k in ("candidate", "tip_nm", "label")}
                        for spot in slots
                    ]
                    for arm, slots in r["ranked"].items()
                },
            )
            for name, r in full["cases"].items()
        },
    )


def _forecast(parents, receipt, out):
    if _sha(receipt) != _PARENT_SHA:
        raise ValueError("Changed #225 parent receipt")
    spec = _isolated(parents, receipt)
    out.mkdir()
    results = {}
    for division, body in spec["divisions"].items():
        entry, _ = division.split("-R")
        source, mapping = _template(parents, entry)
        data = _load(parents / f"{division}.npz")
        for name, start in body["cases"].items():
            if start["status"] != "available":
                continue
            print("sample", name, flush=True)
            folder = out / name
            folder.mkdir()
            results[name] = _generate(
                source,
                data[name],
                data["reference"],
                mapping,
                data["centers"],
                start,
                folder,
            )
    _write(out, "forecast.json", dict(parent_sha256=_sha(receipt), cases=results))
    _write(out, "receipt.json", _receipt(out / "forecast.json"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parents", "receipt", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    _forecast(args.parents, args.receipt, args.output)
