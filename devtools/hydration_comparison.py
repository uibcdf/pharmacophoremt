"""Retrospective water comparison using only deposited case records (#210)."""

import hashlib
import json
from collections import Counter
from math import dist
from pathlib import Path

_EVIDENCE = Path(__file__).resolve().parents[1] / "devguide/evidence"
_FILES = (
    "hsp90_water_replacement_20261229.json",
    "cona_water_retention_20261229.json",
    "fkbp51_methyl_water_20261229.json",
    "galectin_contact_series_20261228.json",
    "galectin_hydration_sites_20261228.json",
)


def _fits(data, prefixes):
    if data["length_unit"] != "angstrom":
        raise ValueError("Check distances")
    for pair, fits in data["fits"].items():
        parent, mobile = pair.split("/")
        if mobile.startswith(prefixes):
            for fit, result in fits.items():
                yield pair, fit, result, data["copies"][parent], data["copies"][mobile]


def _crystals(hsp, cona, fkbp):
    for pair, fit, result, _, mobile in _fits(hsp, ("4FCQ", "4FCR")):
        contacts = mobile["contacts"]
        for site in ("target", "control"):
            nearest = result[site]
            for radius in result["tests"]:
                yield dict(
                    case="Hsp90/" + site,
                    pair=pair,
                    fit=fit,
                    radius=float(radius),
                    water=nearest["water"],
                    distance=nearest["distance"],
                    path=nearest["partners"],
                    cutoff=3.5,
                    tip=None
                    if site == "control"
                    else dict(
                        atom=mobile["tip"]["atom"],
                        offset=result["offset"],
                        role="acceptor",
                        nd2=contacts["tip_nd2"],
                        angle=contacts["approach"],
                        passes=contacts["distance_ok"] and contacts["angle120"],
                    ),
                )
    for pair, fit, result, _, mobile in _fits(cona, ("3D4K",)):
        distance, water = result["nearest"][0]
        contacts = mobile["contacts"]
        for radius in result["tests"]:
            for cutoff, bridges in contacts["bridges"].items():
                yield dict(
                    case="ConA",
                    pair=pair,
                    fit=fit,
                    radius=float(radius),
                    water=water,
                    distance=distance,
                    cutoff=float(cutoff),
                    path=water in bridges,
                    tip=dict(
                        atom="O8", offset=result["offset"], direct=contacts["direct"]
                    ),
                )
    for pair, fit, result, parent, mobile in _fits(fkbp, ("7APW", "7APS")):
        distance, water = result["target"]["nearest"][0]
        # Check the water-to-water leg in the mobile coordinates. Without
        # a parent path there is no retention question to score.
        partners = mobile["gln85"][fit.split("_")[-1]]
        waters = mobile["waters"]
        steps = {
            other: round(dist(waters[water]["xyz"], waters[other]["xyz"]), 6)
            for other in partners
            if other != water
        }
        start = "A372" if pair.startswith("7APQ") else "A440"
        source = parent["waters"]
        supported = any(
            other != start and dist(source[start]["xyz"], source[other]["xyz"]) <= 3.5
            for other in parent["gln85"][fit.split("_")[-2]]
        )
        for radius, trial in result["tests"].items():
            yield dict(
                case="FKBP51/" + pair.split("/")[0],
                pair=pair,
                fit=fit,
                radius=float(radius),
                water=water,
                distance=distance,
                cutoff=3.5,
                second_leg=steps,
                path=any(d <= 3.5 for d in steps.values()) if supported else None,
                tip=dict(
                    offset=result["methyl"],
                    role="methyl carbon",
                    checks=trial["checks"],
                    roles=trial["roles"],
                    parent=result["parent"],
                    extra_changes=fkbp["changes"][pair.split("/")[1][:4]],
                ),
            )


def _timed(trace, maps):
    if (
        trace["replica"] != maps["replica"]
        or trace["first_reserved"] != maps["first_reserved"]
    ):
        raise ValueError("Different replicas or splits")
    for fit, data in maps["fits"].items():
        for i, frame in enumerate(trace["frames"]):
            if i < trace["first_reserved"]:
                continue
            if i != frame["structure_index"] or frame["time_ps"] != maps["time_ps"][i]:
                raise ValueError("Different times")
            donors = sorted(
                {
                    b[0]
                    for path in frame["paths"]
                    if len(path) == 2
                    for a, b in [path]
                    if a[0] == b[2] == 19261 and a[2] == 2249 and b[0] in (496, 497)
                }
            )
            labels = Counter()
            for model in data["maps"].values():
                for trial in model["trials"].values():
                    conflict = any(
                        j == i and 19261 in ids for j, _, ids in trial["conflicts"]
                    )
                    labels[
                        "ambiguous"
                        if conflict
                        else "assigned"
                        if 19261 in trial["frames"][i]
                        else "unassigned"
                    ] += 1
            yield dict(
                fit=fit,
                time_ps=frame["time_ps"],
                structure_index=i,
                donors=donors,
                both=donors == [496, 497],
                inside=19261 in data["event_sphere"][i],
                displacement_A=round(data["displacement_nm"][i] * 10, 6),
                map_status=dict(labels),
            )


def _outcome(inside, path):
    if path is None:
        return "unassessed"
    return ("inside_" if inside else "outside_") + ("path" if path else "broken")


def _compare():
    inputs = {f: (_EVIDENCE / f).read_bytes() for f in _FILES}
    hsp, cona, fkbp, trace, maps = map(json.loads, inputs.values())
    hashes = {f: hashlib.sha256(raw).hexdigest() for f, raw in inputs.items()}
    if maps["contacts_sha256"] != hashes[_FILES[3]]:
        raise ValueError("The contact trace changed")
    counts = {}
    for row in _crystals(hsp, cona, fkbp):
        key = (
            f"{row['case']} {row['fit'].split('_')[0]} {row['radius']} {row['cutoff']}"
        )
        counts.setdefault(key, Counter())[
            _outcome(row["distance"] <= row["radius"], row["path"])
        ] += 1
    series = list(_timed(trace, maps))
    for row in series:
        counts.setdefault("Gal3 " + row["fit"], Counter())[
            _outcome(row["inside"], row["both"])
        ] += 1
    return dict(inputs=hashes, comparisons=counts, reserved=series)


if __name__ == "__main__":
    print(json.dumps(_compare(), indent=2, sort_keys=True))
