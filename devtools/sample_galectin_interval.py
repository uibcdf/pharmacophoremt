"""Generate the short Gal3–thiolactose control defined in PHMT #203."""

import argparse
import hashlib
import json
from pathlib import Path

import molsysmt as msm
import numpy as np
import openmm as mm
from openmm import app, unit

from devtools.galectin_water_paths import _INPUTS, _OXYGENS, _nm, _require

_REPLICA = "galectin-203-a"
_STEPS = range(1000, 3001, 50)


def _model(root):
    for name in ("solvated_system.prmtop", "solvated_system.pdb"):
        _require(
            hashlib.sha256((root / name).read_bytes()).hexdigest() == _INPUTS[name],
            f"Changed {name}",
        )
    amber = app.AmberPrmtopFile(str(root / "solvated_system.prmtop"))
    pdb = app.PDBFile(str(root / "solvated_system.pdb"))

    def identity(a):
        return a.index, a.name, a.element, a.residue.index, a.residue.name

    _require(
        [identity(a) for a in amber.topology.atoms()]
        == [identity(a) for a in pdb.topology.atoms()],
        "Atom order or residue mismatch",
    )
    cell = np.array(
        amber.topology.getPeriodicBoxVectors().value_in_unit(unit.nanometer)
    )
    np.testing.assert_allclose(
        cell,
        pdb.topology.getPeriodicBoxVectors().value_in_unit(unit.nanometer),
        atol=0.00005,
        rtol=0,
    )
    model = amber.createSystem(
        nonbondedMethod=app.PME,
        nonbondedCutoff=1 * unit.nanometer,
        ewaldErrorTolerance=0.0005,
        constraints=app.HBonds,
        rigidWater=False,
        removeCMMotion=True,
    )
    _require(
        model.getNumParticles() == 23767 and model.getNumConstraints() == 15472,
        "Unexpected AMBER model",
    )
    force = next(f for f in model.getForces() if isinstance(f, mm.NonbondedForce))
    charges = []
    for i in range(23767):
        q, sigma, epsilon = force.getParticleParameters(i)
        charges.append(q.value_in_unit(unit.elementary_charge))
        if i >= 2275:
            oxygen = (i - 2275) % 3 == 0
            _require(
                abs(charges[-1] - (-0.834 if oxygen else 0.417)) < 1e-7,
                "Water charge changed",
            )
            well = epsilon.value_in_unit(unit.kilojoule_per_mole)
            _require(
                abs(well - (0.635968 if oxygen else 0)) < 1e-6, "Water LJ well changed"
            )
            if oxygen:
                _require(
                    abs(sigma.value_in_unit(unit.nanometer) - 0.31507524) < 1e-7,
                    "Water oxygen LJ size changed",
                )
    _require(abs(sum(charges) - 4) < 1e-5, "Unexpected net charge")
    # Check the actual constraints and angle terms in this particular file.
    constraints = {}
    for i in range(model.getNumConstraints()):
        a, b, length = model.getConstraintParameters(i)
        if max(a, b) >= 2275:
            constraints[tuple(sorted((a, b)))] = length.value_in_unit(unit.nanometer)
    _require(
        set(constraints) == {(o, h) for o in _OXYGENS for h in (o + 1, o + 2)},
        "Unexpected water constraints",
    )
    np.testing.assert_allclose(list(constraints.values()), 0.09572, atol=1e-8, rtol=0)
    angles = next(f for f in model.getForces() if isinstance(f, mm.HarmonicAngleForce))
    centers = []
    for i in range(angles.getNumAngles()):
        h1, o, h2, theta, k = angles.getAngleParameters(i)
        if o >= 2275:
            _require({h1, h2} == {o + 1, o + 2}, "Wrong water hydrogen")
            _require(
                abs(theta.value_in_unit(unit.radian) - 1.82421813) < 1e-7,
                "Water angle changed",
            )
            _require(
                abs(k.value_in_unit(unit.kilojoule_per_mole / unit.radian**2) - 836.8)
                < 1e-5,
                "Water angle stiffness changed",
            )
            centers.append(o)
    np.testing.assert_array_equal(sorted(centers), _OXYGENS)
    return amber.topology, model, pdb.positions, cell


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    topology, model, positions, cell = _model(args.inputs)
    args.output.mkdir(parents=True, exist_ok=False)
    timestep = 1 * unit.femtosecond
    thermostat = mm.LangevinMiddleIntegrator(
        300 * unit.kelvin, 1 / unit.picosecond, timestep
    )
    thermostat.setRandomNumberSeed(20301)
    platform = mm.Platform.getPlatformByName("CPU")
    sim = app.Simulation(
        topology,
        model,
        thermostat,
        platform,
        {"Threads": "1", "DeterministicForces": "true"},
    )
    props = {
        p: platform.getPropertyValue(sim.context, p)
        for p in platform.getPropertyNames()
    }
    _require(props["Threads"] == "1", "Check CPU budget")
    print("Engine", mm.__version__, props, flush=True)
    sim.context.setPositions(positions)
    sim.minimizeEnergy(
        tolerance=10 * unit.kilojoule_per_mole / unit.nanometer, maxIterations=250
    )
    initial = (
        sim.context.getState(energy=True)
        .getPotentialEnergy()
        .value_in_unit(unit.kilojoule_per_mole)
    )
    _require(np.isfinite(initial), "Nonfinite minimized energy")
    print("After minimization", initial, "kJ/mol", flush=True)
    reports, xyz, boxes = [], [], []
    with (args.output / "sample.dcd").open("xb") as stream:
        dcd = app.DCDFile(
            stream, topology, timestep, firstStep=_STEPS.start, interval=_STEPS.step
        )
        for k, step in enumerate(_STEPS):
            opts = (
                {}
                if k
                else {
                    "temperature": msm.pyunitwizard.quantity(300, "K"),
                    "random_seed": 20302,
                }
            )
            snapshot = msm.molecular_dynamics.run_steps(
                sim, _STEPS.step if k else step, **opts
            )
            report = snapshot["report"]
            state = snapshot["structures"]
            pos = _nm(state.coordinates)[0]
            box = _nm(state.box)[0]
            np.testing.assert_allclose(box, cell, rtol=0, atol=1e-10)
            _require(
                report["final_step"] == step
                and abs(report["final_time_ps"] - step / 1000) < 1e-10,
                "Unexpected clock",
            )
            _require(
                np.isfinite(pos).all()
                and np.isfinite(
                    [
                        report["potential_energy_kj_per_mol"],
                        report["kinetic_energy_kj_per_mol"],
                    ]
                ).all(),
                "Nonfinite state",
            )
            reports.append(report)
            xyz.append(pos)
            boxes.append(box)
            dcd.writeModel(
                pos * unit.nanometer, periodicBoxVectors=box * unit.nanometer
            )
            if k % 10 == 0:
                print(
                    step,
                    report["final_time_ps"],
                    report["potential_energy_kj_per_mol"],
                    flush=True,
                )
    np.savez(
        args.output / "trace.npz",
        nm=xyz,
        box_nm=boxes,
        step=list(_STEPS),
        time_ps=[r["final_time_ps"] for r in reports],
    )
    record = {
        "replica": _REPLICA,
        "input_sha256": {
            k: v for k, v in _INPUTS.items() if k.endswith((".prmtop", ".pdb"))
        },
        "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "openmm_system_sha256": hashlib.sha256(
            mm.XmlSerializer.serialize(model).encode()
        ).hexdigest(),
        "platform_properties": props,
        "integrator_seed": 20301,
        "minimized_potential_kj_mol": initial,
        "frames": reports,
    }
    (args.output / "clock.json").write_text(
        json.dumps(record, indent=2, allow_nan=False) + "\n"
    )
    print("Complete", len(reports), "saved frames")


if __name__ == "__main__":
    main()
