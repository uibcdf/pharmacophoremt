"""Check Gal3 assignments by reading the original DCD in angstrom, independently of MolSysMT."""

import argparse
import hashlib
import json
from importlib.metadata import version
from pathlib import Path

import MDAnalysis as mda
import numpy as np
from MDAnalysis.lib.distances import minimize_vectors
from scipy.spatial.transform import Rotation


def _digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read(root, sample, clock, shifts):
    pdb = root / "solvated_system.pdb"
    dcd = sample / "sample.dcd"
    if (
        _digest(pdb)
        != "aa98baf86da3473f863a182dc77a39c89f7fa5e3eca80400dc51282c942f8545"
        or _digest(dcd)
        != "4519425415116a27c21f729ae7d1d2fbaa683efbe5a008f1721afbc0fe7caba7"
    ):
        raise ValueError("Check DCD and PDB provenance")
    system = mda.Universe(str(pdb), str(dcd))
    reference = mda.Universe(str(pdb))
    ref = reference.atoms.positions.astype(float)
    ca = reference.select_atoms("chainID A and name CA")
    fits = {
        "local": ca[
            np.isin(ca.resids, [144, 158, 160, 165, 174, 181, 184, 186])
        ].indices,
        "all": ca.indices,
    }
    ligand = reference.select_atoms("resname UNK and not element H").indices
    oxygens = np.arange(2275, len(ref), 3)
    np.testing.assert_array_equal(
        [len(fits["local"]), len(ca), len(ligand), len(oxygens)], [8, 138, 23, 7164]
    )
    origin = ref[ligand].mean(axis=0)
    aligned = {key: [] for key in fits}
    for i, (ts, time) in enumerate(zip(system.trajectory, clock, strict=True)):
        np.testing.assert_allclose(ts.time, time, atol=1e-6, rtol=0)
        np.testing.assert_allclose(ts.dimensions[3:], 90, atol=1e-6, rtol=0)
        x = ts.positions.astype(float)
        water = origin + minimize_vectors(x[oxygens] - origin, ts.dimensions)
        offsets = (water - x[oxygens]) / ts.dimensions[:3]
        np.testing.assert_allclose(offsets, shifts[i], atol=1e-6, rtol=0)
        for key, ids in fits.items():
            initial = x[ids].mean(axis=0)
            final = ref[ids].mean(axis=0)
            rotation, _ = Rotation.align_vectors(ref[ids] - final, x[ids] - initial)
            aligned[key].append((rotation.apply(water - initial) + final) / 10)
    return ref[ligand] / 10, aligned


def _verify(root, sample, run):
    case = json.loads((run / "sites.json").read_text())
    with np.load(run / "images.npz") as img:
        shifts = img["offsets"]
    ligand, aligned = _read(root, sample, case["time_ps"], shifts)
    oxygen = np.arange(2275, 23767, 3)
    target = int(np.where(oxygen == 19261)[0].item())
    summary = {
        "versions": {p: version(p) for p in ("MDAnalysis", "scipy", "numpy")},
        "verifier_sha256": _digest(Path(__file__)),
        "sites_sha256": _digest(run / "sites.json"),
    }
    with np.load(run / "points.npz") as table:
        np.testing.assert_allclose(table["ligand_nm"], ligand, atol=1e-6, rtol=0)
        for name, frames in aligned.items():
            fit = case["fits"][name]
            points = table[name]
            peak, checked = 0.0, 0
            for i, x in enumerate(frames):
                rows = points[points[:, 0] == i]
                source = (rows[:, 1] - 2275) // 3
                np.testing.assert_array_equal(oxygen[source], rows[:, 1])
                np.testing.assert_array_equal(shifts[i, source], rows[:, 5:])
                errors = np.abs(rows[:, 2:5] / 1e6 - x[source])
                np.testing.assert_allclose(errors, 0, atol=1e-5, rtol=0)
                peak = max(peak, float(errors.max()))
                inside = np.zeros(len(x), dtype=bool)
                for atom in ligand:
                    inside |= np.linalg.norm(x - atom, axis=1) <= 0.45
                np.testing.assert_equal(int(inside.sum()), fit["pocket_counts"][i])
                delta = np.linalg.norm(x - frames[29][target], axis=1)
                np.testing.assert_allclose(
                    delta[target], fit["displacement_nm"][i], atol=1e-5, rtol=0
                )
                np.testing.assert_array_equal(
                    oxygen[delta <= 0.12], fit["event_sphere"][i]
                )
                for model in fit["maps"].values():
                    centers = np.array(model["centers_nm"]).reshape(-1, 3)
                    dist = np.linalg.norm(x[:, None] - centers[None], axis=-1)
                    for radius, r in model["trials"].items():
                        found = [set(oxygen[col <= float(radius)]) for col in dist.T]
                        total = set().union(*found)
                        np.testing.assert_equal(
                            len(set(oxygen[inside]) - total), r["unassigned"][i]
                        )
                        for j, (current, value) in enumerate(
                            zip(found, r["frames"][i], strict=True)
                        ):
                            shared = any(
                                k != j and current & other
                                for k, other in enumerate(found)
                            )
                            if shared or len(current) > 1:
                                if (
                                    value is not None
                                    or [i, j, sorted(current)] not in r["conflicts"]
                                ):
                                    raise ValueError("Different ambiguity")
                            elif value != next(iter(current), -1):
                                raise ValueError(
                                    f"Different assignment for {name} {i} {j} {radius}"
                                )
                            checked += 1
            summary[name] = dict(
                max_coordinate_error_nm=peak,
                checked_site_frames=checked,
                event_displacement_nm=[
                    float(np.linalg.norm(x[target] - frames[29][target]))
                    for x in frames[29:33]
                ],
            )
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("inputs", "sample", "run"):
        parser.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    summary = _verify(args.inputs, args.sample, args.run)
    with (args.run / "independent.json").open("x") as file:
        json.dump(summary, file, indent=2, allow_nan=False)
        file.write("\n")
    print(summary)


if __name__ == "__main__":
    main()
