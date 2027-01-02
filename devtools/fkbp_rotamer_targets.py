"""Select recurrent FKBP Tyr openings by the source of the clearance change."""

import argparse
import json
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np

from devtools.fkbp12_ensemble import _PAIRS, _SITE, _coordinates, _sha, _source
from devtools.fkbp_directions import _INPUTS, _SECOND, _vectors
from devtools.fkbp_elastic_targets import _ENTRIES, _paths
from devtools.fkbp_recurrence import _check_inputs
from devtools.fkbp_transfer import _load

_TERMS = ("donor", "axis", "blocker")
_PROBE = 0.30


def _opening(margins):
    return np.flatnonzero((margins[:-1, 0] <= -0.005) & (margins[1:, 0] >= 0.005))


def _contributions(start, increments):
    """Average marginal distance gains with the same blocker identity."""
    effect = np.zeros_like(increments[:, :, 0])
    for order in permutations(range(3)):
        separation = start.copy()
        before = np.linalg.norm(separation, axis=1)
        for term in order:
            separation += increments[:, term]
            after = np.linalg.norm(separation, axis=1)
            effect[:, term] += (after - before) / 6
            before = after
    return effect


def _archive(root, original, scratch, entry, *, replica=1):
    folder = original / "input" if entry == "2ppp_A" else root / "input"
    archive = folder / f"{entry}.zip"
    if _sha(archive) != _INPUTS[entry][0]:
        raise ValueError("ATLAS archive digest changed")
    pdb, xtc = f"{entry}.pdb", f"{entry}_prod_R{replica}_fit.xtc"
    with ZipFile(archive) as source:
        for member in (pdb, xtc):
            source.extract(member, scratch)
    site = _SITE if entry == "2ppp_A" else _SECOND
    donors = [(site[_SITE.index(res)], *atoms) for res, *atoms in _PAIRS]
    system, mapping = _source(scratch, entry=entry, site=site, donors=donors)
    base, _ = _paths(root, "nm", entry)
    if {k: np.asarray(v).tolist() for k, v in mapping.items()} != json.loads(
        (base / "mapping.json").read_text()
    ):
        raise ValueError("Source identity changed")
    return system, mapping, scratch / xtc


def _source_pairs(xtc, wanted, ref):
    import mdtraj

    result = {}
    with mdtraj.formats.XTCTrajectoryFile(str(xtc)) as reader:
        for i in sorted({0, *map(int, wanted)}):
            reader.seek(i)
            x, t, step, _ = reader.read(1)
            if x.shape != (1, len(ref), 3) or t[0] != 10 * i or step[0] != 5000 * i:
                raise ValueError("Unexpected XTC observation")
            result[i] = x[0].astype(float)
    np.testing.assert_allclose(result[0], ref, atol=1e-4, rtol=0)
    return result


def _aligned(positions, trace, ix):
    return positions @ trace["rotation"][ix] + trace["translation"][ix]


def _verify_projection(positions, indices, previous, reference, mapping):
    for begin in range(0, len(indices), 32):
        part = slice(begin, begin + 32)
        result = _vectors(positions[part], reference, mapping)
        where = indices[part]
        for key in ("targets", "directions", "margins"):
            np.testing.assert_allclose(
                result[key], previous[key][where], atol=1e-6, rtol=0
            )
        np.testing.assert_array_equal(result["nearest"], previous["nearest"][where])


def _choose(origins, contribution):
    result = {}
    used = set()
    mechanism = contribution.argmax(axis=1)
    for j, name in enumerate(_TERMS):
        rows = np.flatnonzero(mechanism == j)
        middle = np.median(contribution[rows], axis=0) if len(rows) else None
        ranked = sorted(
            rows,
            key=lambda row: (
                float(np.linalg.norm(contribution[row] - middle)),
                int(origins[row]),
            ),
        )
        selected = next(
            (
                row
                for row in ranked
                if not used.intersection((int(origins[row]), int(origins[row]) + 1))
            ),
            None,
        )
        if selected is not None:
            used.update((int(origins[selected]), int(origins[selected]) + 1))
        result[name] = (int(len(rows)), None if selected is None else int(selected))
    return result


def _case(root, original, entry, scratch, out):
    base, kin = _paths(root, "nm", entry)
    ang, ang_kin = _paths(root, "ang", entry)
    labels = _load(kin / "labels.npz")["directional"]
    np.testing.assert_array_equal(labels, _load(ang_kin / "labels.npz")["directional"])
    traces = [_load(base / f"R{i}.npz") for i in (1, 2, 3)]
    for i, t in enumerate(traces, 1):
        other = _load(ang / f"R{i}.npz")
        for key in (
            "targets",
            "margins",
            "directions",
            "nearest",
            "rotation",
            "translation",
            "ps",
            "step",
        ):
            np.testing.assert_allclose(t[key], other[key], atol=1e-10, rtol=0)
        np.testing.assert_array_equal(t["ps"], np.arange(1, 10001) * 10)
        np.testing.assert_array_equal(
            _opening(t["margins"]), _opening(other["margins"])
        )
    trace = traces[0]
    origins = _opening(trace["margins"])
    system, mapping, xtc = _archive(root, original, scratch, entry)
    ref = _coordinates(system)[0]
    indices = np.unique(np.r_[origins, origins + 1])
    raw = _source_pairs(xtc, indices + 1, ref)
    _verify_projection(
        np.stack([raw[i + 1] for i in indices]), indices, trace, ref, mapping
    )
    starts, ends = (
        _aligned(np.stack([raw[i + 1] for i in index]), trace, index)
        for index in (origins, origins + 1)
    )
    i = np.arange(len(origins))
    blocked_by = trace["nearest"][origins, 0]
    donor = int(mapping["pairs"][0, 0])
    direction = _PROBE * trace["directions"][:, 0]
    start = starts[:, donor] + direction[origins] - starts[i, blocked_by]
    increments = np.stack(
        (
            ends[:, donor] - starts[:, donor],
            direction[origins + 1] - direction[origins],
            starts[i, blocked_by] - ends[i, blocked_by],
        ),
        axis=1,
    )
    contribution = _contributions(start, increments)
    final_distance = np.linalg.norm(start + increments.sum(axis=1), axis=1)
    np.testing.assert_allclose(
        np.linalg.norm(start, axis=1),
        trace["margins"][origins, 0] + 0.12,
        atol=1e-8,
        rtol=0,
    )
    switch = trace["margins"][origins + 1, 0] + 0.12 - final_distance
    np.testing.assert_allclose(
        contribution.sum(axis=1) + switch,
        trace["margins"][origins + 1, 0] - trace["margins"][origins, 0],
        atol=1e-8,
        rtol=0,
    )
    assert np.max(switch) <= 1e-8
    cases = {}
    arrays = dict(reference=ref)
    for name, (count, row) in _choose(origins, contribution).items():
        selected = None
        if row is not None:
            t = int(origins[row])
            where = [t, t + 1]
            coordinates = np.stack([raw[i + 1] for i in where])
            arrays[name] = coordinates
            selected = dict(
                indices=[t + 1, t + 2],
                times_ps=(trace["ps"][where]).astype(int).tolist(),
                contribution_nm=contribution[row].tolist(),
                switch_nm=float(switch[row]),
                tip_nm=trace["targets"][where, 0].tolist(),
                clearance_nm=trace["margins"][where, 0].tolist(),
                nearest=trace["nearest"][where, 0].tolist(),
                nearest_keys=[mapping["keys"][i] for i in trace["nearest"][where, 0]],
                classes=labels[0, where].tolist(),
            )
        cases[name] = dict(count=count, chosen=selected)
    np.savez_compressed(out / f"{entry}.npz", **arrays)
    receipt = {k: np.asarray(v).tolist() for k, v in mapping.items()}
    (out / f"{entry}-mapping.json").write_text(json.dumps(receipt))
    result = dict(
        replica_counts=[len(_opening(t["margins"])) for t in traces], cases=cases
    )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("transfer", "original", "output"):
        parser.add_argument(field, type=Path)
    a = parser.parse_args()
    _check_inputs(a.transfer)
    a.output.mkdir()
    result = {}
    for entry in _ENTRIES:
        with TemporaryDirectory() as scratch:
            result[entry] = _case(
                a.transfer, a.original, entry, Path(scratch), a.output
            )
        print(entry, result[entry]["replica_counts"], flush=True)
    with (a.output / "targets.json").open("x") as stream:
        print(json.dumps(result, indent=2, allow_nan=False), file=stream)


if __name__ == "__main__":
    main()
