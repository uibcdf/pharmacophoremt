"""Offline guided and expert exercise on the authenticated attempt3 capsule.

Run start, resume and check in separate processes. Keep the run tree private.
The only label is identity with the supplied query source.
"""

import argparse
import csv
import json
from contextlib import closing
from pathlib import Path
from time import monotonic, sleep
from uuid import uuid4

import ackredit
import molsysmt as msm

import pharmacophoremt as ph
from devtools import pubchem3d_exercise as pilot
from pharmacophoremt import screening
from pharmacophoremt_results import (
    ScreeningRunError,
    ScreeningRunStore,
    ScreeningRunView,
    canonical_json,
)

_ANCHOR = "Caffeine anchor"
_WORK = [
    dict(work_key=key, source_key=f"PubChemCID:{cid}", occurrence_key=f"selected:{i}")
    for i, (key, (cid, *_)) in enumerate(
        zip(pilot._WORK_KEYS, pilot._CASE, strict=True)
    )
]
_SCORE = "seeded_hit@1"


def _write(path, data):
    with path.open("x", encoding="utf-8") as stream:
        stream.write(canonical_json(data) + "\n")


def _caffeine(capsule):
    return msm.h5msm.read(str(capsule / "cid-2519/prepared.h5msm"))


def _build(capsule, out):
    import molsysviewer as mv

    options = dict(features=["hb acceptor"], radius="0.15 nm")
    # A later browser click has its own context. Keep the edit at the
    # interactive default while recording the construction of each source.
    with ph.attribution():
        original = ph.modeler.from_ligand(_caffeine(capsule), **options)
    original_text = ph.io.as_json(original)
    sites = json.loads(original_text)["interaction_sites"]
    assert sites == pilot._json(capsule / "query.json")["interaction_sites"]
    assert [s["metadata"]["atom_indices"] for s in sites] == [[0], [1], [5]]
    variant = ph.modeler.edit_pharmacophore(
        original, site_indices=[0], radius="0.05 nm", name=_ANCHOR
    )
    assert ph.io.as_json(original) == original_text
    ph.io.to_json(original, str(out / "original.json"))
    ph.io.to_json(variant, str(out / "variant.json"))
    sites[0]["shape"]["radius"] = 0.05
    saved = pilot._json(out / "variant.json")
    assert saved["units"]["length"] == "nm" and sites == saved["interaction_sites"]
    assert saved["metadata"]["operation"] == "edit_constraints"

    with mv.View() as view:
        addon, action = _panel(view)
        with ph.attribution():
            source = addon.modeler.from_ligand(
                _caffeine(capsule), selection="all", structure_index=0, **options
            )
        base = addon.models.add(source)
        edited = action(
            "edit_model",
            model_id=base,
            site_index=0,
            radius=0.05,
            weight=None,
            essential=None,
            name=_ANCHOR,
        )["selected"]
        assert base != edited and addon.models.export_json(base) == original_text
        download = action("save_model", model_id=edited)["download"]
        assert download == ph.io.as_json(variant)
        (out / "download.json").write_text(download, encoding="utf-8")


def _panel(view):
    view.addons.enable("pharmacophoremt")
    widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
    replies = []
    widget.send = replies.append
    widget.on_mount(view)

    def action(name, /, **values):
        replies.clear()
        widget.handle_action(view, name, values)
        return replies[-1]

    return view.addons.pharmacophoremt, action


def _guided(capsule, out, *, resume):
    import molsysviewer as mv

    with mv.View() as view:
        addon, action = _panel(view)
        screen = addon.screening
        directory = out / "panel"
        if resume:
            opened = action("open_prepared", path=str(directory), local_execution=True)
            job = opened["selected_prepared"]
            assert job == pilot._json(out / "plan.json")["run_id"]
            assert opened["prepared_state"]["phase"] == "stopped"
        else:
            query = action("open_model", text=(out / "download.json").read_text())[
                "selected"
            ]
            job = screen.attach_pubchem3d_pilot(
                directory,
                capsule / "snapshot-manifest.json",
                query,
                max_trials=10_000,
                local_execution=True,
            )
        plan = screen.review_prepared(job)
        assert plan["work_items"] == _WORK
        declaration = plan["context"]["compatibility"]["prepared_snapshot"]
        assert (
            declaration["manifest_sha256"]
            == pilot._identity((capsule / "snapshot-manifest.json").read_bytes())[
                "sha256"
            ]
        )
        assert plan["query"] == pilot._identity((out / "variant.json").read_bytes())
        if resume:
            assert plan == pilot._json(out / "plan.json")
        else:
            _write(out / "plan.json", plan)
        review = action("review_prepared", prepared_id=job)
        assert all(
            k in review["prepared_plan"]
            for k in (*pilot._WORK_KEYS, plan["query"]["sha256"], "seeded_hit", "10000")
        )
        started = action(
            "start_prepared",
            prepared_id=job,
            prepared_review=review["prepared_review"],
            max_confirmations=None if resume else 1,
        )
        assert started["prepared_state"]["active"]
        deadline = monotonic() + plan["limits"]["wall_seconds"] + 10
        while (state := screen.prepared_progress(job))["active"]:
            if monotonic() >= deadline:
                screen.stop_prepared(job)
                raise TimeoutError("Prepared worker did not close in time")
            sleep(0.1)
        assert state["phase"] == ("complete" if resume else "stopped"), state
        assert state["confirmed"]["committed_work"] == (3 if resume else 1)
        if resume:
            attachment = action("inspect_prepared", prepared_id=job)["selected_run"]
            details = {}
            for key in pilot._WORK_KEYS:
                reply = action("inspect_saved_work", run_id=attachment, work_key=key)
                details[key] = reply["saved_work_detail"]
                assert "Seed trials" in details[key]
            _write(out / "details.json", details)
            for fmt in ("jsonl", "csv"):
                reply = action(
                    "export_prepared",
                    prepared_id=job,
                    file_format=fmt,
                    path=str(out / f"panel.{fmt}"),
                )
                _write(out / f"panel-{fmt}.json", json.loads(reply["prepared_export"]))


def _entries(capsule):
    for row, (cid, *_) in zip(_WORK, pilot._CASE, strict=True):
        path = capsule / f"cid-{cid}/prepared.h5msm"
        yield screening.PreparedInput(molecular_system=msm.h5msm.read(str(path)), **row)


def _require_context(saved, current):
    changed = sorted(
        key
        for key in saved.keys() | current.keys()
        if key not in saved or key not in current or saved[key] != current[key]
    )
    if changed:
        raise ValueError(
            f"Prepared run context differs in {', '.join(changed)}. "
            "Keep the saved run intact. Restore its recorded environment "
            "or start a new exercise in an empty directory."
        )


def _plan(out, name):
    recorded = pilot._json(out / "plan.json")
    query = "original" if name == "original" else "variant"
    plan = screening.build_prepared_run_plan(
        out / f"{query}.json",
        compatibility=recorded["context"]["compatibility"],
        screening_method="rigid",
        score_method="seeded_hit",
        on_error="record",
        constructor_options={
            "search_method": "seeded_hit",
            "max_trials": 1 if name == "limited" else 10_000,
        },
        evaluation_options={"structure_index": 0, "chemical_state": "reference"},
    )
    if name == "expert":
        _require_context(recorded["context"], plan.context)
        assert plan.describe() == {k: recorded[k] for k in ("query", "context")}
    return plan


def _expert(capsule, out, *, resume):
    plan = _plan(out, "expert")
    path = str(out / "expert.sqlite3")
    settings = dict(context=plan.context, manifest_path=str(out / "work.jsonl"))
    if resume:
        try:
            with ScreeningRunStore.open(
                path, query_bytes=_plan(out, "original").query_bytes, **settings
            ):
                raise AssertionError("Resumed with the wrong query")
        except ScreeningRunError as error:
            assert error.extra["binding"] == "query"
        store = ScreeningRunStore.open(path, query_bytes=plan.query_bytes, **settings)
    else:
        store = ScreeningRunStore.create(
            path,
            run_id=uuid4().hex,
            query_bytes=plan.query_bytes,
            **settings,
        )
    with store, closing(_entries(capsule)) as inputs:
        with closing(
            screening.resume_prepared_run(store, inputs, plan=plan)
        ) as confirmations:
            if resume:
                assert [c["work_key"] for c in confirmations] == list(
                    pilot._WORK_KEYS[1:]
                )
            else:
                assert next(confirmations)["work_key"] == pilot._WORK_KEYS[0]


def _control(capsule, out, name):
    with screening.PreparedScreeningRun.create(
        str(out / f"{name}.sqlite3"),
        plan=_plan(out, name),
        manifest_path=str(out / "work.jsonl"),
        run_id=uuid4().hex,
    ) as control:
        with closing(control.resume(_entries(capsule))) as newly_confirmed:
            assert [c["work_key"] for c in newly_confirmed] == list(pilot._WORK_KEYS)


def _reader(out, name):
    path = out / "panel/results.sqlite3" if name == "panel" else out / f"{name}.sqlite3"
    return ScreeningRunView.open(str(path))


def _validation(reader):
    # Label the query source explicitly. These are not assay observations.
    with ph.attribution():
        return ph.validation.summarize_screening_run(
            reader,
            [
                {"input_index": i, "label": int(cid == 2519)}
                for i, (cid, *_) in enumerate(pilot._CASE)
            ],
            input_mapping=[
                {"input_index": i, "work_key": key}
                for i, key in enumerate(pilot._WORK_KEYS)
            ],
            score_method="seeded_hit",
            source_metadata={"label": "query source identity only"},
        )


def _partial(out):
    checks = []
    for name in ("panel", "expert"):
        with _reader(out, name) as reader:
            pending = [r["work_key"] for r in reader.work_items(status="pending")]
            assert pending == list(pilot._WORK_KEYS[1:])
            summary = _validation(reader)
            assert (
                summary["n_total"] == 3
                and summary["n_pending_work"] == summary["n_unscored"] == 2
            )
            assert summary["n_evaluated"] == 1 and summary["scores"] == [0]
            assert summary["n_native_failed"] == 0
            checks.append(
                dict(
                    run_id=reader.configuration["run_id"],
                    pending=pending,
                    first=list(reader.results()),
                )
            )
    assert checks[0]["first"] == checks[1]["first"]
    assert checks[0]["run_id"] != checks[1]["run_id"]
    return checks


def _start(capsule, out):
    out.mkdir()
    _build(capsule, out)
    # Match the worker's default optional attribution setting in the Python run.
    # Keep independent captures for construction and validation.
    _guided(capsule, out, resume=False)
    with (out / "work.jsonl").open("x", encoding="utf-8") as stream:
        for row in _WORK:
            stream.write(canonical_json(row) + "\n")
    assert (out / "work.jsonl").read_bytes() == (
        out / "panel/manifest.jsonl"
    ).read_bytes()
    _expert(capsule, out, resume=False)
    _write(out / "partial.json", _partial(out))


def _resume(capsule, out):
    assert _partial(out) == pilot._json(out / "partial.json")
    _guided(capsule, out, resume=True)
    _expert(capsule, out, resume=True)
    for name in ("original", "limited"):
        _control(capsule, out, name)


def _assignments(outcome, sites):
    from math import dist, isclose

    from pharmacophoremt import pyunitwizard as puw

    def lengths(record, field=None):
        value = puw.QuantityRecord.from_dict(record).to_quantity(
            field=field, unit="nm", dimensionality={"[L]": 1}
        )
        return puw.get_value(value, to_unit="nm")

    native = outcome["native_result"]
    xyz = lengths(native["alignment"]["aligned_atom_coordinates"])[0]
    records = sorted(native["assignments"], key=lambda item: item["site_index"])
    assert [a["site_index"] for a in records] == [0, 1, 2]
    atoms = []
    for site, record in zip(sites, records, strict=True):
        (atom,) = record["atom_indices"]
        assert atom in native["recognition"]["hydrogen_bond"]["acceptor_atom_indices"]
        assert record["feature"] == "hb acceptor"
        observed = dist(xyz[atom], site["shape"]["center"])
        assert observed <= site["shape"]["radius"]
        assert isclose(
            observed,
            float(lengths(record["distance"], "distance")),
            rel_tol=0,
            abs_tol=1e-12,
        )
        atoms.append(atom)
    return atoms


def _read(out, name, destination):
    with _reader(out, name) as reader:
        config = reader.configuration
        plan = _plan(out, name)
        assert reader.query_bytes == plan.query_bytes
        _require_context(config["context"], plan.context)
        assert (
            config["manifest_sha256"]
            == pilot._identity((out / "work.jsonl").read_bytes())["sha256"]
        )
        ranked = reader.top_results(score_method=_SCORE, limit=3)
        assert ranked["summary"]["attempts"] == dict(started=3, staged=3, committed=3)
        assert ranked["summary"]["manifest_work_complete"]
        rows = list(reader.results())
        assert len(rows) == 3
        for row, identity in zip(rows, _WORK, strict=True):
            assert all(row[k] == v for k, v in identity.items())
            assert row["score_method"] == _SCORE
            assert reader.work_item(row["work_key"])["attempts"] == dict(
                started=1, staged=1, committed=1
            )
        summary = _validation(reader)
        assert summary["n_total"] == 3 and summary["n_pending_work"] == 0
        assert summary["n_evaluated"] + summary["n_unscored"] == 3
        assert summary["n_native_failed"] == summary["n_unscored"]
        order = [r["manifest_ordinal"] for r in ranked["records"]]
        if name == "limited":
            assert summary["n_unscored"] == 3 and not order
            for row in rows:
                assert row["ranking_score"] is None
                assert row["native_result"]["error"]["stage"] == "search_budget"
        else:
            assert summary["labels"] == [0, 0, 1] and summary["scores"] == [0, 1, 1]
            assert order == [1, 2, 0]
            negative = rows[0]["native_result"]
            assert negative["pose_evaluated"] is False and negative["fit_value"] is None
            assert negative["search"]["enumeration_complete"]
            assert negative["recognition"]["hydrogen_bond"][
                "acceptor_atom_indices"
            ] == [0, 1]
            query = json.loads(reader.query_bytes)
            assert query["units"]["length"] == "nm"
            sites = query["interaction_sites"]
            assert _assignments(rows[1], sites) == (
                [0, 1, 3] if name == "original" else [1, 0, 3]
            )
            assert _assignments(rows[2], sites) == [0, 1, 5]
        exports = {}
        for fmt, export in (("jsonl", reader.to_jsonl), ("csv", reader.to_csv)):
            path = destination / f"{name}.{fmt}"
            receipt = export(path)
            identity = pilot._identity(path.read_bytes())
            assert all(receipt[k] == v for k, v in identity.items())
            assert receipt["pending_work"] == 0 and receipt["exported_records"] == 3
            if name == "panel":
                download = pilot._json(out / f"panel-{fmt}.json")
                assert dict(download, path=receipt["path"]) == receipt
                assert path.read_bytes() == (out / f"panel.{fmt}").read_bytes()
            exports[fmt] = identity
        with (destination / f"{name}.csv").open() as stream:
            scalar = list(csv.DictReader(stream))
        assert [r["work_key"] for r in scalar] == list(pilot._WORK_KEYS)
        if name == "limited":
            assert all(r["ranking_score"] == "" for r in scalar)
        return dict(
            run_id=config["run_id"],
            query=config["query_sha256"],
            order=order,
            scores=[row["ranking_score"] for row in rows],
            exports=exports,
            evaluated=summary["n_evaluated"],
            unscored=summary["n_unscored"],
        ), rows


def _check(out, destination):
    destination.mkdir()
    assert (out / "variant.json").read_bytes() == (out / "download.json").read_bytes()
    summary = {}
    partial = pilot._json(out / "partial.json")
    for i, name in enumerate(("panel", "expert", "original", "limited")):
        summary[name], rows = _read(out, name, destination)
        if i < 2:
            assert partial[i]["run_id"] == summary[name]["run_id"]
            assert partial[i]["first"] == rows[:1]
    assert len({r["run_id"] for r in summary.values()}) == 4
    assert (
        summary["panel"]["query"]
        == summary["expert"]["query"]
        == summary["limited"]["query"]
    )
    assert summary["original"]["query"] != summary["panel"]["query"]
    for fmt in ("jsonl", "csv"):
        assert (destination / f"panel.{fmt}").read_bytes() == (
            destination / f"expert.{fmt}"
        ).read_bytes()
    assert (destination / "original.csv").read_bytes() == (
        destination / "expert.csv"
    ).read_bytes()
    assert (destination / "original.jsonl").read_bytes() != (
        destination / "expert.jsonl"
    ).read_bytes()
    details = pilot._json(out / "details.json")
    assert "No pose was fitted" in details[pilot._WORK_KEYS[0]]
    assert "Site 0 · hb acceptor · atoms [1]" in details[pilot._WORK_KEYS[1]]
    _write(destination / "summary.json", summary)
    print(json.dumps(summary, indent=2))


def main():
    if not __debug__:
        raise RuntimeError("This exercise requires assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("start", "resume", "check"))
    parser.add_argument("capsule", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument(
        "--destination", type=Path, help="Fresh folder for the read-only check"
    )
    args = parser.parse_args()
    if args.destination is not None and args.step != "check":
        parser.error("--destination only applies to check")
    cap, out = args.capsule.resolve(), args.out.resolve()
    destination = args.destination or (
        out / "verified" if args.step == "check" else out
    )
    identities = pilot._verify_capsule(cap, False)
    with (
        ackredit.session("Edited caffeine query"),
        ackredit.capture(args.step) as capture,
    ):
        if args.step == "start":
            _start(cap, out)
        elif args.step == "resume":
            _resume(cap, out)
        else:
            _check(out, destination)
    assert pilot._verify_capsule(cap, False) == identities
    with (destination / f"{args.step}-attribution.json").open(
        "x", encoding="utf-8"
    ) as stream:
        stream.write(capture.attribution.to_json() + "\n")
    print(f"{args.step} complete")


if __name__ == "__main__":
    main()
