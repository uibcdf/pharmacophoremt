"""Calibrate fixed-atom refinement against measured FKBP opening pairs."""

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from devtools.fkbp12_ensemble import _coordinates, _sha
from devtools.fkbp_coupled_motion import _PRIOR, _regions, _verify_manifest
from devtools.fkbp_elastic_targets import _paths
from devtools.fkbp_recurrence import _check_inputs
from devtools.fkbp_rotamer_comparison import _COORDINATES, _TARGETS, _Measure, _system
from devtools.fkbp_rotamer_targets import _archive
from devtools.fkbp_transfer import _load

_COUPLED = "bcb966bb4c9ea5f9252676c74a13fa1838f281939feb6bcdb30aa0483813be36"
_POLICIES = ("distal", "segments", "protected", "all")
_CONTROLS = ("blocked", "open")
_CAP = 160
_REPEAT = 320
_RECIPE = dict(
    forcefield="AMBER14",
    constraints=None,
    rigid_water=False,
    implicit_solvent=None,
    non_bonded_method="no cutoff",
)


def _peptides(keys, edges):
    """Residue adjacency by stored cross-residue C–N bonds."""
    result = {}
    for a, b in edges:
        ra, _, aa = keys[a]
        rb, _, ab = keys[b]
        if ra != rb and {aa, ab} == {"C", "N"}:
            result.setdefault(ra, set()).add(rb)
            result.setdefault(rb, set()).add(ra)
    return result


def _masks(keys, edges, fixed, regions, protect):
    indices = np.arange(len(keys))
    distal = np.setdiff1d(indices, np.intersect1d(*fixed))
    residues = {keys[group["atoms"][0]][0] for group in regions}
    neighbors = _peptides(keys, edges)
    active = residues | {
        neighbor for residue in residues for neighbor in neighbors.get(residue, ())
    }
    segment = np.array([i for i, key in enumerate(keys) if key[0] in active])
    protected = np.setdiff1d(segment, protect)
    if not len(distal) or not np.isin(distal, segment).all() or not len(protected):
        raise ValueError("Invalid Tyr and Asp mobility")
    return dict(distal=distal, segments=segment, protected=protected, all=indices)


def _crossing(edges, mobile, count):
    mask = np.zeros(count, dtype=bool)
    mask[mobile] = True
    a, b = edges.T
    return edges[mask[a] != mask[b]]


def _seams(before, after, crossing, keys):
    a, b = crossing.T
    changes = np.linalg.norm(after[b] - after[a], axis=1) - np.linalg.norm(
        before[b] - before[a], axis=1
    )
    if not len(crossing):
        return dict(count=0, max_delta_nm=None, atoms=None)
    i = int(np.argmax(abs(changes)))
    return dict(
        count=len(crossing),
        max_delta_nm=float(abs(changes[i])),
        atoms=[list(keys[k]) for k in crossing[i]],
        signed_delta_nm=float(changes[i]),
    )


def _minimize(system, mobile, cap):
    import molsysmt as msm
    import openmm

    from pharmacophoremt import pyunitwizard as puw

    try:
        output = msm.molecular_mechanics.potential_energy_minimization(
            system,
            mobile_selection=mobile.tolist(),
            recipe=_RECIPE,
            platform="CPU",
            platform_properties={"Threads": "1"},
            max_iterations=cap,
            force_tolerance="10 kJ/(mol*nm)",
            return_report=True,
        )
    except (ValueError, RuntimeError, openmm.OpenMMException) as error:
        return None, dict(status="failed", reason=f"{type(error).__name__}: {error}")
    report = output["report"]
    np.testing.assert_array_equal(report["mobile_atom_indices"], mobile)
    np.testing.assert_array_equal(report["mobile_particle_indices"], mobile)
    details = {
        key: report[key]
        for key in (
            "schema",
            "model_selection",
            "stop_reason",
            "converged",
            "iterations",
            "force_measure",
            "method",
            "platform",
            "parameterization_check",
        )
        if key in report
    }
    for key, unit in (
        ("force_rms", "kJ/mol/nm"),
        ("engine_force_tolerance", "kJ/mol/nm"),
        ("force_tolerance", "kJ/mol/nm"),
        ("initial_energy", "kJ/mol"),
        ("final_energy", "kJ/mol"),
    ):
        details[key] = float(puw.get_value(report[key], to_unit=unit))
    details["status"] = "measured"
    return _coordinates(output["molecular_system"])[0], details


def _outcome(endpoint, state):
    row = endpoint.get("geometry", {})
    if row.get("status") != "measured":
        return ["unmeasured"]
    failed = []
    if not row["structural"]:
        failed.append("geometry")
    if endpoint["anchor_max_shift_nm"] > 0.02:
        failed.append("anchors")
    if state == "blocked":
        if row["clearance_nm"] > 0:
            failed.append("unexpected_opening")
    else:
        if row["clearance_nm"] <= 0:
            failed.append("obstructed")
        if row["target_error_nm"] > 0.05:
            failed.append("off_target")
    return failed


def _gate(results):
    return {
        policy: {
            state: sum(not _outcome(r[policy][state], state) for r in results.values())
            for state in _CONTROLS
        }
        for policy in next(iter(results.values()))
    }


def _select(tallies, expected):
    return next(
        (
            p
            for p in ("segments", "protected")
            if all(tallies[p][s] == expected for s in _CONTROLS)
        ),
        None,
    )


@dataclass
class _Case:
    template: object
    points: dict
    masks: dict
    target: dict
    measure: _Measure
    mapping: dict
    protect: np.ndarray

    def run(self, state, policy, cap, archive):
        start = self.points[state]
        mobile = self.masks[policy]
        xyz, report = _minimize(_system(self.template, start), mobile, cap)
        endpoint = dict(minimization=report)
        if xyz is not None:
            fixed = np.setdiff1d(np.arange(len(xyz)), mobile)
            np.testing.assert_array_equal(xyz[fixed], start[fixed])
            anchors = self.mapping["anchors"]
            movement = np.linalg.norm(xyz[anchors] - start[anchors], axis=1)
            edges = _crossing(self.mapping["edges"], mobile, len(xyz))
            endpoint.update(
                geometry=self.measure(xyz),
                anchor_max_shift_nm=float(movement.max()),
                seam=_seams(start, xyz, edges, self.mapping["keys"]),
            )
            np.save(archive, xyz, allow_pickle=False)
        endpoint["failed"] = _outcome(endpoint, state)
        return endpoint


def _load_cases(transfer, original, prior, selected):
    _verify_manifest(prior, digest=_COUPLED)
    _verify_manifest(selected, digest=_PRIOR)
    _check_inputs(transfer)
    root = selected / "selected"
    manifest = root / "targets.json"
    if _sha(manifest) != _TARGETS:
        raise ValueError("Changed frozen target selection")
    results = {}
    series = json.loads(manifest.read_text())
    for entry, record in series.items():
        path = root / f"{entry}.npz"
        if _sha(path) != _COORDINATES[entry]:
            raise ValueError("Changed original FKBP observations")
        original_frames = _load(path)
        _, kin = _paths(transfer, "nm", entry)
        centers = _load(kin / "models.npz")["directional"]
        with TemporaryDirectory() as scratch:
            template, mapping, _ = _archive(transfer, original, Path(scratch), entry)
        for name, choice in record["cases"].items():
            target = choice["chosen"]
            if not target:
                continue
            label = f"{entry}-{name}"
            x = _load(prior / "measured" / label / "coordinates.npz")
            points = {
                "blocked": x["blocked_00"],
                "open": x["open_11"],
                "placed": x["placed_11"],
            }
            np.testing.assert_allclose(
                np.stack((points["blocked"], points["open"])),
                original_frames[name],
                rtol=0,
                atol=1e-10,
            )
            measure = _Measure(
                points["blocked"],
                original_frames["reference"],
                mapping,
                centers,
                target,
            )
            _, fixed, _, regions = _regions(
                _system(template, points["blocked"]), mapping, target
            )
            protect = np.unique(
                [*target["nearest"], *mapping["anchors"], *mapping["pairs"][0]]
            )
            masks = _masks(mapping["keys"], mapping["edges"], fixed, regions, protect)
            for i, state in enumerate(_CONTROLS):
                evidence = measure(points[state])
                np.testing.assert_allclose(
                    evidence["tip_nm"], target["tip_nm"][i], rtol=0, atol=1e-9
                )
                np.testing.assert_allclose(
                    evidence["clearance_nm"],
                    target["clearance_nm"][i],
                    rtol=0,
                    atol=1e-9,
                )
                assert (evidence["nearest"], evidence["label"]) == (
                    target["nearest"][i],
                    target["classes"][i],
                )
                assert not _outcome(
                    dict(geometry=evidence, anchor_max_shift_nm=0.0), state
                )
            results[label] = _Case(
                template, points, masks, target, measure, mapping, protect
            )
    return results


def _write(out, name, value):
    with (out / name).open("x") as stream:
        print(json.dumps(value, indent=2, allow_nan=False), file=stream)


def _run(transfer, original, prior, selected, out):
    cases = _load_cases(transfer, original, prior, selected)
    out.mkdir()
    configuration = {}
    for name, case in cases.items():
        (out / name).mkdir()
        configuration[name] = dict(
            target=case.target,
            protected=case.protect.tolist(),
            masks={k: v.tolist() for k, v in case.masks.items()},
            initial={k: case.measure(v) for k, v in case.points.items()},
        )
    _write(out, "configuration.json", dict(recipe=_RECIPE, cases=configuration))
    primary = {}
    for name, case in cases.items():
        primary[name] = {}
        for policy in _POLICIES:
            primary[name][policy] = {}
            print(name, policy, flush=True)
            for state in _CONTROLS:
                primary[name][policy][state] = case.run(
                    state, policy, _CAP, out / name / f"160-{policy}-{state}.npy"
                )
    _write(out, "primary.json", primary)
    tally = _gate(primary)
    chosen = _select(tally, len(cases))
    repeat = {}
    if chosen is not None:
        for name, case in cases.items():
            print(name, chosen, "extended controls", flush=True)
            repeat[name] = {
                chosen: {
                    state: case.run(
                        state, chosen, _REPEAT, out / name / f"320-{chosen}-{state}.npy"
                    )
                    for state in _CONTROLS
                }
            }
    _write(out, "repeat.json", repeat)
    promoted = (
        chosen
        if repeat and all(n == len(cases) for n in _gate(repeat)[chosen].values())
        else None
    )
    _write(
        out,
        "decision.json",
        dict(
            primary=tally,
            chosen=chosen,
            repeat=_gate(repeat) if repeat else None,
            promoted=promoted,
        ),
    )
    final = {}
    if promoted is not None:
        for name, case in cases.items():
            print(name, promoted, "placement", flush=True)
            final[name] = case.run(
                "placed", promoted, _REPEAT, out / name / f"320-{promoted}-placed.npy"
            )
    _write(out, "candidates.json", final)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("transfer", "original", "prior", "selected", "output"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    _run(args.transfer, args.original, args.prior, args.selected, args.output)
