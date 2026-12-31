"""Local zinc first-shell control. All geometry in angstroms (#194)."""

import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

_HASH = {
    "2CBA": "d7a08ca5881cba92fa0152fa73e6931c194ba5123cdc2c78b9d62dc9055ee931",
    "1CA2": "8e6392a25c03fe10addfd11baabc0c4190129ab2f005e62d05fe768b2f8f3280",
    "3KS3": "00f09358091c00df59333f4d37189b12898e8e714df2784bd2d1d306ae7e8f63",
}
_NITROGENS = ((94, "NE2"), (96, "NE2"), (119, "ND1"))


def _extract(path):
    import gemmi

    if hashlib.sha256(path.read_bytes()).hexdigest() != _HASH[path.stem]:
        raise ValueError("Review the coordinate revision")
    chain = gemmi.read_structure(str(path))[0]["A"]
    (zn,) = [a for r in chain if r.name == "ZN" for a in r if a.element.name == "Zn"]
    atoms = {}
    alternate = {}
    for residue in chain:
        if residue.het_flag != "A":
            continue
        for a in residue:
            if a.element.name == "H" or a.occ <= 0:
                continue
            k = (residue.seqid.num, a.name)
            if k in atoms:
                alternate[k] = True
                if (a.occ, -ord(a.altloc)) <= (atoms[k].occ, -ord(atoms[k].altloc)):
                    continue
            atoms[k] = a
    if any(key in alternate for key in _NITROGENS):
        raise ValueError("Ambiguous coordinating side chain")
    return (
        np.array(zn.pos.tolist()),
        {k: np.array(a.pos.tolist()) for k, a in atoms.items()},
        len(alternate),
    )


def _project(zn, atoms):
    axes = np.stack([atoms[k] - zn for k in _NITROGENS])
    distances = np.linalg.norm(axes, axis=1)
    normal = -(axes / distances[:, None]).sum(axis=0)
    point = zn + 2 * normal / np.linalg.norm(normal)
    values = np.linalg.norm(np.stack(list(atoms.values())) - point, axis=1)
    return point, distances, float(values.min() - 1.2), list(atoms)[values.argmin()]


def _match(a, b, tol):
    from pharmacophoremt import (
        Pharmacophore,
        compare_pharmacophores,
    )
    from pharmacophoremt import (
        pyunitwizard as puw,
    )
    from pharmacophoremt.interaction_site import InteractionSite
    from pharmacophoremt.interaction_site.shape import Point

    def obj(center):
        model = Pharmacophore()
        model.add_interaction_site(
            InteractionSite(Point(puw.quantity(center, "angstrom")), "hb acceptor")
        )
        return model

    return bool(
        compare_pharmacophores(obj(a), obj(b), distance_tolerance=f"{tol} angstrom")[
            "n_matches"
        ]
    )


def _measure(folder):
    entries = {code: _extract(folder / f"{code}.cif") for code in _HASH}
    metal, reference, _ = entries["2CBA"]
    ref, _, margin, _ = _project(metal, reference)
    if _match(ref, ref + [1.5, 0, 0], 0.6):
        raise ValueError("Failed displaced control")
    result = []
    turn = Rotation.from_rotvec([0.3, -0.7, 0.2])
    for code, (zn, atoms, alternates) in entries.items():
        for fit in ("chain", "local"):
            indices = sorted(
                k
                for k in reference.keys() & atoms.keys()
                if k[1] == "CA"
                and k[0] not in (94, 96, 119)
                and (fit == "chain" or np.linalg.norm(reference[k] - metal) <= 10)
            )
            x, y = (np.stack([p[k] for k in indices]) for p in (atoms, reference))
            rot, _ = Rotation.align_vectors(y - y.mean(axis=0), x - x.mean(axis=0))

            def align(q):
                return rot.apply(q - x.mean(axis=0)) + y.mean(axis=0)

            point, lengths, clearance, witness = _project(zn, atoms)
            aligned = align(point)
            shift = float(np.linalg.norm(align(zn) - metal))
            offset = float(np.linalg.norm(aligned - ref))
            same = clearance * margin > 0
            tests = {}
            for tol in (0.3, 0.6, 1.0):
                verdict = _match(ref, aligned, tol)
                rigid = _match(turn.apply(ref) + 9, turn.apply(aligned) + 9, tol)
                if verdict != rigid or verdict != (offset <= tol):
                    raise ValueError("Native and direct point tests disagree")
                tests[str(tol)] = verdict
            result.append(
                dict(
                    code=code,
                    fit=fit,
                    anchors=len(indices),
                    alternate_atoms=alternates,
                    coordinating_A=lengths.tolist(),
                    metal_shift_A=shift,
                    probe_shift_A=offset,
                    margin_A=clearance,
                    nearest=list(witness),
                    matched=tests,
                    clearance_preserved=same,
                    eligible=bool(
                        np.all((1.8 <= lengths) & (lengths <= 2.4)) and shift <= 0.5
                    ),
                )
            )
    return result


if __name__ == "__main__":
    import sys

    import ackredit

    import pharmacophoremt as phmt
    from pharmacophoremt import pyunitwizard as puw

    with (
        ackredit.session("hCA II"),
        ackredit.capture("Zinc geometry") as capture,
        phmt.attribution(),
    ):
        records = []
        for unit in ("nm", "angstrom"):
            with puw.context(
                standard_units=[
                    unit,
                    "ps",
                    "radians",
                    "K",
                    "kJ/mol",
                    "kJ/mol/nm",
                    "1/ps",
                ]
            ):
                records.append(_measure(Path(sys.argv[1])))
        if records[0] != records[1]:
            raise ValueError("Unit-sensitive zinc control")
    print(
        json.dumps(
            dict(
                results=records[0],
                attribution=json.loads(capture.attribution.to_json()),
            ),
            sort_keys=True,
            indent=2,
        )
    )
