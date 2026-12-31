"""Audit the #214 registration and two synthetic exchanges without changing choices."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from devtools.blind_redocking import _check, _index, _sha, _slots, _strict

_ADMISSION = "6bd8b0b75ee2ef46063e10d16673eadd4ed9c69ff824df211bbbd00f4f496b5c"
_PRODUCER = "d1bc16e863315ab06efbf2ac2bd2be3028d3ce59e0ed855779c7a90845ba2411"


def _read(path, digest=None):
    if digest and _sha(path) != digest:
        raise ValueError(f"Unregistered evidence in {path.name}")
    return json.loads(path.read_bytes(), object_pairs_hook=_strict)


def _admission(slots, entries, previous):
    grouped = defaultdict(list)
    for search in slots:
        grouped[search["key"]].append(search)
    if set(grouped) != set(entries):
        raise ValueError("Registration and preparation keys disagree")
    counts = Counter()
    by_target = {}
    for key, group in grouped.items():
        if sorted(s["seed"] for s in group) != [123, 124, 125]:
            raise ValueError("Incomplete or substituted seeds")
        record = entries[key]
        if type(record["admitted"]) is not bool:
            raise ValueError("Unknown admission status")
        pdb = key.split("/")[0]
        status = "admitted" if record["admitted"] else "not_admitted"
        counts[status] += len(group)
        by_target[key] = dict(
            status=status,
            seen_pdb=pdb in previous,
            ligand=record["ligand_source"],
            protein_h=record["protein_hydrogens"],
            water_h=record["all_water_hydrogens"],
            searches=[s["search_id"] for s in group],
        )
    return dict(
        submitted_ids=len(slots),
        previous_entries=sorted(previous),
        by_target=by_target,
        preparation=dict(counts),
    )


def _account(slots, decisions, comparison):
    # The verified reader has already rejected reordered or incomplete results.
    choices = {s["search_id"]: s for s in decisions["slots"]}
    per_target = defaultdict(Counter)
    rows = _index(dict(slots=comparison["rows"]), [s["search_id"] for s in slots])
    for registration, row in zip(slots, rows, strict=True):
        reason = choices[row["search_id"]]["status"]
        if reason == "returned":
            reason = (
                "missing_measurement"
                if row["opportunity"] == "unavailable"
                else "measured"
            )
        per_target[registration["key"]][reason] += 1
    totals = sum(per_target.values(), Counter())
    if totals.total() != len(slots) or totals["measured"] + comparison[
        "opportunities"
    ].get("unavailable", 0) != len(slots):
        raise ValueError("Denominators disagree")
    return dict(
        counts=dict(totals),
        per_target={k: dict(v) for k, v in per_target.items()},
        measured=totals["measured"],
        with_executed_empty=totals["measured"] + totals["empty"],
        submitted=len(slots),
        opportunities=comparison["opportunities"],
    )


def _audit(transfer, binding, roundtrip):
    registration = transfer / "slots.json"
    _slots(registration)
    slots = _read(registration)["slots"]
    old = _read(
        Path(__file__).resolve().parents[1]
        / "devguide/evidence/ensemble_decisions_20261231.json"
    )
    previous = set(old["provider"]) | {k.split("_")[0] for k in old["panels"]}
    status = _admission(slots, _read(binding / "admission.json", _ADMISSION), previous)
    expected = _read(binding / "blind_summary.json", _PRODUCER)
    if _read(roundtrip / "summary.json") != expected:
        raise ValueError("BindingMT synthetic comparison changed")
    synthetic = {}
    for key, base in (("producer", roundtrip), ("consumer", transfer / "final-app")):
        results = []
        for unit in ("nm", "angstrom"):
            folder = base / unit
            if key == "producer":
                for part in ("searches", "choices", "outcomes", "comparison"):
                    if _sha(folder / (part + ".json")) != expected[unit][part]:
                        raise ValueError("Producer fixture changed")
                a, b, c, d = (
                    "searches.json",
                    "outcomes.json",
                    "choice.sha256",
                    "comparison.json",
                )
            else:
                a, b, c, d = (
                    "synthetic-search.json",
                    "synthetic-outcomes.json",
                    "frozen-digest.txt",
                    "replay.json",
                )
            choices = folder / "choices.json"
            receipt = _check(
                registration,
                folder / a,
                choices,
                (folder / c).read_text().strip(),
                folder / b,
            )
            if receipt != _read(folder / d):
                raise ValueError("Replay changed")
            results.append(_account(slots, _read(choices), receipt))
        if results[0] != results[1]:
            raise ValueError("Unit policies disagree")
        synthetic[key] = results[0]
    return dict(registration=status, synthetic=synthetic)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("transfer", "binding", "roundtrip"):
        parser.add_argument(name, type=Path)
    print(json.dumps(_audit(**vars(parser.parse_args())), sort_keys=True, indent=2))
