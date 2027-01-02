"""Compare a signed FKBP target with matched ElastNetMT draws."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from devtools.fkbp12_ensemble import _coordinates, _sha
from devtools.fkbp_directions import _vectors
from devtools.fkbp_elastic_targets import _TYR, _freeze, _materialize
from devtools.fkbp_partition import _nearest, _vector
from devtools.fkbp_recurrence import _check_inputs

_MODE_INDICES = (0, 2, 5)
_AMPLITUDES = (0.02, 0.04, 0.08)
_TARGETS = "7b03b9f0df47bf9d095bfd2504f850246fe9bec85680dfa4e81a023d97b9cd34"


def _guide(response, goal):
    coefficients, _, rank, singular = np.linalg.lstsq(response, goal, rcond=1e-12)
    magnitude = np.linalg.norm(coefficients)
    if not np.isfinite(magnitude) or magnitude <= 1e-12:
        raise ValueError("No supported response to the registered target")
    return coefficients / magnitude, dict(
        rank=int(rank),
        singular=singular.tolist(),
        residual_nm=float(np.linalg.norm(response @ coefficients - goal)),
        goal_norm_nm=float(np.linalg.norm(goal)),
    )


def _draws(guided):
    control = np.random.default_rng(219).normal(size=(12, 3))
    control /= np.linalg.norm(control, axis=1, keepdims=True)
    return np.vstack((guided, control))


def _sample(network, coefficients, amplitude, path, *, refine=None):
    import elastnetmt as enm

    kwargs = dict(
        model=network,
        mode_indices=list(_MODE_INDICES),
        relative_coefficients=coefficients,
        amplitude=f"{amplitude} nm",
        generations=1,
        max_parents=len(coefficients),
        cluster_radius="0.001 angstrom",
        clustering="average",
        output_selection="all",
        interpolation_scope="component",
        retain_proposal_coordinates=True,
    )
    if refine is not None:
        kwargs["refine"] = refine
    samples = enm.sample_conformations(**kwargs)
    samples.save(path)
    loaded = enm.SampledConformations.load(path)
    by_draw = {}
    for row in loaded.proposal_history:
        if row["parent_structure_index"] != 0:
            raise ValueError("Expected the original blocked parent for every draw")
        by_draw[row["draw_index"]] = row
    if len(loaded.proposal_history) != len(coefficients) or set(by_draw) != set(
        range(len(coefficients))
    ):
        raise ValueError("Draw denominator changed")
    return loaded, by_draw


def _tip_and_clearance(trace):
    return np.c_[trace["targets"][:, _TYR], trace["margins"][:, _TYR]]


def _geometry(point, parent, change):
    direction = change[:3] / np.linalg.norm(change[:3])
    displacement = point[:3] - parent[:3]
    signed = float(displacement @ direction)
    perpendicular = float(np.linalg.norm(displacement - signed * direction))
    return signed, perpendicular


def _row(coords, ref, mapping, centers, target, inspection):
    quality = inspection is None or (
        inspection["limiting_bond"] is not None
        and abs(inspection["limiting_bond"]["change_nm"]) <= 0.03
        and not inspection["new_close_pairs"]
    )
    pairs = mapping["pairs"]
    lengths = np.linalg.norm(coords[pairs[:, 0]] - coords[pairs[:, 1]], axis=1)
    if not np.all((lengths > 0.07) & (lengths < 0.14)):
        return dict(
            assessed=False,
            reason="donor_length",
            structural=False,
            xh_lengths_nm=lengths.tolist(),
            inspection=inspection,
        )
    trace = _vectors(coords[None], ref, mapping)
    label = int(_nearest(_vector(trace), centers)[0][0])
    point = _tip_and_clearance(trace)[0]
    delta = np.asarray(target["change_nm"])
    parent = np.asarray([*target["tip_nm"][0], target["clearance_nm"][0]])
    signed, perpendicular = _geometry(point, parent, delta)
    half = np.linalg.norm(delta[:3]) / 2
    return dict(
        assessed=label >= 0,
        label=label,
        tip_nm=point[:3].tolist(),
        clearance_nm=float(point[3]),
        nearest=int(trace["nearest"][0, _TYR]),
        signed_nm=signed,
        perpendicular_nm=perpendicular,
        xh_lengths_nm=lengths.tolist(),
        structural=bool(quality),
        reproduced=bool(
            label == target["classes"][1]
            and point[3] > 0
            and signed >= half
            and perpendicular <= half
        ),
        inspection=inspection,
    )


def _relax(system, *, max_iterations=60):
    import molsysmt as msm

    from pharmacophoremt import pyunitwizard as puw

    outcome = msm.molecular_mechanics.potential_energy_minimization(
        system,
        platform="CPU",
        max_iterations=max_iterations,
        return_report=True,
    )
    report = outcome["report"]
    record = {
        key: report[key]
        for key in (
            "converged",
            "iterations",
            "stop_reason",
            "force_measure",
            "platform",
        )
        if key in report
    }
    for name, unit, suffix in (
        ("initial_energy", "kJ/mol", "kJ_mol"),
        ("final_energy", "kJ/mol", "kJ_mol"),
        ("force_rms", "kJ/mol/nm", "kJ_mol_nm"),
        ("force_tolerance", "kJ/mol/nm", "kJ_mol_nm"),
    ):
        if report.get(name) is not None:
            record[f"{name}_{suffix}"] = float(
                puw.get_value(report[name], to_unit=unit)
            )
    return outcome["molecular_system"], record


def _stage(samples, draws, mapping, ref, centers, target, observed):
    import elastnetmt as enm

    raw = samples.proposal_coordinates_nm
    final = _coordinates(samples.molecular_system)
    np.testing.assert_array_equal(samples.atom_indices, np.arange(len(mapping["keys"])))
    np.testing.assert_allclose(raw[0], observed[0], atol=1e-12, rtol=0)
    np.testing.assert_allclose(final[0], observed[0], atol=1e-12, rtol=0)
    inspected = enm.inspect_sampled_motion(
        samples,
        mapping["pairs"][_TYR],
        projection_fit_atoms=mapping["anchors"],
    )
    reports = {item["draw"]["draw_index"]: item for item in inspected["rows"]}
    # The provider fits each child to the parent. Use that same reference here.
    for xyz, stage in ((raw, "proposal"), (final, "final")):
        tips = _vectors(xyz, observed[0], mapping)["targets"][:, _TYR]
        for idx, evidence in reports.items():
            i = draws[idx]["structure_index"]
            np.testing.assert_allclose(
                tips[i] - tips[0],
                evidence[stage]["projection"]["displacement_nm"],
                atol=1e-8,
                rtol=0,
            )
    records = []
    for idx, draw in sorted(draws.items()):
        record = dict(draw=draw)
        if idx in reports:
            i = draw["structure_index"]
            evidence = reports[idx]
            record.update(
                proposal=_row(
                    raw[i], ref, mapping, centers, target, evidence["proposal"]
                ),
                final=_row(final[i], ref, mapping, centers, target, evidence["final"]),
            )
        records.append(record)
    return records


def _experiment(transfer, original, entry, target, out):
    import elastnetmt as enm

    out.mkdir()
    with TemporaryDirectory() as scratch:
        system, ref, mapping, centers, observed = _materialize(
            transfer,
            original,
            Path(scratch) / entry,
            entry,
            target,
        )
    network = enm.AnisotropicNetworkModel(
        system,
        selection='atom_name=="CA"',
        structure_index=0,
        cutoff="12 angstrom",
        pbc=False,
    )
    print(entry, "signed probes", flush=True)
    probes, identities = _sample(
        network, np.r_[np.eye(3), -np.eye(3)], 0.001, out / "probes.zip"
    )
    indices = [row["structure_index"] for _, row in sorted(identities.items())]
    x = probes.proposal_coordinates_nm
    checks = _stage(probes, identities, mapping, ref, centers, target, observed)
    for item in checks:
        np.testing.assert_allclose(
            item["proposal"]["inspection"]["node_rms_nm"], 0.001, atol=1e-8, rtol=0
        )
    projected = _tip_and_clearance(_vectors(x[indices], ref, mapping))
    response = (projected[:3] - projected[3:]).T / 0.002
    coefficients, fit = _guide(response, np.asarray(target["change_nm"]))
    all_draws = _draws(coefficients)
    try:
        parent, parent_report = _relax(system)
    except (ValueError, RuntimeError) as err:
        parent_row = dict(status="failed", error=f"{type(err).__name__}: {err}")
    else:
        parent_row = dict(
            status="measured",
            report=parent_report,
            endpoints=_row(
                _coordinates(parent)[0], ref, mapping, centers, target, None
            ),
        )
        np.save(out / "relaxed-parent.npy", _coordinates(parent)[0])

    groups = {}
    for amplitude in _AMPLITUDES:
        reports = []
        tag = f"{amplitude:.2f}"
        print(entry, tag, "nm", flush=True)

        def relax(candidate):
            number = len(reports)
            try:
                result, report = _relax(candidate)
            except (ValueError, RuntimeError) as err:
                reports.append(
                    dict(status="failed", error=f"{type(err).__name__}: {err}")
                )
                result = candidate
            else:
                reports.append(dict(status="measured", report=report))
            print(entry, "relaxation", number, reports[-1]["status"], flush=True)
            return result

        # Use unrefined clustering membership at every amplitude. The primary
        # relaxation run explicitly records any changed representative choices.
        samples, draws = _sample(network, all_draws, amplitude, out / f"{tag}.zip")
        comparisons = _stage(samples, draws, mapping, ref, centers, target, observed)
        for item in comparisons:
            if "proposal" in item:
                np.testing.assert_allclose(
                    item["proposal"]["inspection"]["node_rms_nm"],
                    amplitude,
                    atol=1e-8,
                    rtol=0,
                )
        groups[tag] = dict(unrefined=comparisons)
        if amplitude == 0.04:
            refined, final_draws = _sample(
                network, all_draws, amplitude, out / f"{tag}-relaxed.zip", refine=relax
            )
            staged = _stage(
                refined, final_draws, mapping, ref, centers, target, observed
            )
            if len(reports) != len(final_draws):
                raise ValueError("Check callback order and count")
            for idx, record in enumerate(staged):
                draw = record["draw"]
                record["relaxation"] = reports[draw["proposal_index"]]
                if (
                    "final" not in record
                    or record["relaxation"]["status"] != "measured"
                ):
                    continue
                np.testing.assert_allclose(
                    record["proposal"]["tip_nm"],
                    comparisons[idx]["proposal"]["tip_nm"],
                    atol=1e-9,
                    rtol=0,
                )
                final = record["final"]
                base = parent_row.get("endpoints", {})
                if "tip_nm" in final and "tip_nm" in base:
                    final["relative_to_relaxed_parent_nm"] = (
                        np.array(final["tip_nm"]) - base["tip_nm"]
                    ).tolist()
                    final["clearance_vs_relaxed_parent_nm"] = (
                        final["clearance_nm"] - base["clearance_nm"]
                    )
            groups[tag]["relaxed"] = staged

    return dict(
        target=target,
        response=fit,
        jacobian=response.tolist(),
        weights=all_draws.tolist(),
        signed_probes=checks,
        groups=groups,
        relaxed_parent=parent_row,
        mapping={
            "tyr": mapping["pairs"][_TYR].tolist(),
            "anchors": mapping["anchors"],
            "reference_blockers": [mapping["keys"][i] for i in target["nearest"]],
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("transfer", "original", "targets", "output"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    _check_inputs(args.transfer)
    if _sha(args.targets) != _TARGETS:
        raise ValueError("Target selection changed after registration")
    targets = json.loads(args.targets.read_text())
    if (
        _freeze(args.transfer, "nm") != targets
        or _freeze(args.transfer, "ang") != targets
    ):
        raise ValueError("Target selection differs across input branches")
    args.output.mkdir()
    result = {}
    for entry, target in targets.items():
        result[entry] = (
            None
            if target is None
            else _experiment(
                args.transfer, args.original, entry, target, args.output / entry
            )
        )
    with (args.output / "report.json").open("x") as stream:
        print(json.dumps(result, indent=2, allow_nan=False), file=stream)


if __name__ == "__main__":
    main()
