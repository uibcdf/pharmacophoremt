"""Check a bond-preserving ElastNetMT route on the first parent of each FKBP."""

import argparse
from pathlib import Path

import numpy as np

from devtools.fkbp12_ensemble import _coordinates
from devtools.fkbp_coupled_motion import _regions, _residue
from devtools.fkbp_local_calibration import _write
from devtools.fkbp_receptor_nomination import _isolated, _template
from devtools.fkbp_rotamer_comparison import _Measure, _system
from devtools.fkbp_transfer import _load
from devtools.verify_fkbp_rotamer_comparison import _angle_check, _check, _contacts


def _network(system, mapping, blocker):
    import elastnetmt as enm

    sites = [
        _residue(mapping, atom, name)
        for atom, name in ((mapping["pairs"][0, 0], "TYR"), (blocker, "ASP"))
    ]
    selection = np.unique(
        [*mapping["ca"], *(i for site in sites for i in site.values())]
    )
    network = enm.AnisotropicNetworkModel(
        system,
        selection=f"atom_index in {selection.tolist()}",
        cutoff="1.2 nm",
        pbc=False,
    )
    np.testing.assert_array_equal(network.atom_indices, selection)
    return network


def _run(parents, receipt, out):
    import elastnetmt as enm

    from pharmacophoremt import pyunitwizard as puw

    schema = _isolated(parents, receipt)
    summary = {}
    out.mkdir()
    for entry in ("2ppp_A", "3kz7_A"):
        division = f"{entry}-R2"
        case, start = next(
            (name, row)
            for name, row in schema["divisions"][division]["cases"].items()
            if row["status"] == "available"
        )
        template, mapping = _template(parents, entry)
        data = _load(parents / f"{division}.npz")
        parent, ref, centers = (data[k] for k in (case, "reference", "centers"))
        system = _system(template, parent)
        network = _network(system, mapping, start["nearest"])
        groups, _, _, _ = _regions(system, mapping, {"nearest": [start["nearest"]]})
        quartets = [q for group in groups for q in group]
        modes = enm.torsional_modes(network, quartets)
        peak = np.max(abs(modes.angular_modes_rad_per_nm), axis=0)
        amplitudes = np.diag(np.deg2rad(15) / peak)
        samples = enm.sample_torsional_modes(
            network, modes, puw.quantity(np.vstack((amplitudes, -amplitudes)), "nm")
        )
        x = _coordinates(samples.molecular_system)
        measure = _Measure(parent, ref, mapping, centers)
        contacts = _contacts(parent, mapping["heavy"])
        results = []
        for xyz, angles in zip(x, samples.requested_angles_rad, strict=True):
            row = measure(xyz)
            _check(xyz, ref, centers, mapping, None, row, parent, contacts)
            _angle_check(xyz, quartets, angles)
            results.append(row)
        samples.save(out / f"{case}.npz")
        summary[case] = dict(
            rank=int(len(peak)),
            nodes=int(len(network.atom_indices)),
            structures=len(x),
            largest_heavy_bond_change_nm=max(
                row["max_bond_change_nm"] for row in results
            ),
            admissible=sum(row["structural"] for row in results),
            clear=sum(
                row["structural"] and row["clearance_nm"] >= 0.005 for row in results
            ),
        )
        print(case, summary[case], flush=True)
    _write(out, "capability.json", summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parents", "receipt", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    _run(args.parents, args.receipt, args.output)
