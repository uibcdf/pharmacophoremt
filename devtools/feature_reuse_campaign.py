"""Execute, resume or review the fixed feature-reuse campaign on Linux."""

import argparse
import fcntl
import hashlib
import json
import os
import resource
import signal
import subprocess
import sys
from collections import Counter, defaultdict
from contextlib import contextmanager
from datetime import datetime, timezone
from importlib.metadata import version
from importlib.util import find_spec
from pathlib import Path
from statistics import median
from tempfile import NamedTemporaryFile
from time import monotonic, sleep

from devtools.feature_reuse_native_qualification import THREADS, healthy, snapshot
from devtools.feature_reuse_pilot import _PLAN, _binding, _canonical, _compare
from devtools.feature_reuse_plan import ROOT, validate_plan, verify_inputs

_MANIFEST_SCHEMA = "pharmacophoremt.dev.feature_reuse_campaign_manifest@1"
_REPORT_SCHEMA = "pharmacophoremt.dev.feature_reuse_campaign_report@1"
_REVIEW_SCHEMA = "pharmacophoremt.dev.feature_reuse_campaign_review@1"
_VERIFY_KEYS = ("cid-2244:two-mixed:repeat-0", "cid-2244:two-mixed:repeat-1")


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _file_sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _record_sha(record):
    return _sha(_canonical(record).encode())


def _save(path, record):
    encoded = json.dumps(record, indent=2, sort_keys=True, allow_nan=False) + "\n"
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, delete=False
    ) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(encoded)
            stream.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def _read(path):
    return json.loads(path.read_bytes())


@contextmanager
def _campaign_lock(output, *, writable):
    access = fcntl.LOCK_EX if writable else fcntl.LOCK_SH
    with (output / "campaign.lock").open("ab" if writable else "rb") as lock:
        try:
            fcntl.flock(lock, access | fcntl.LOCK_NB)
        except BlockingIOError as error:
            owner = "a writer or reader" if writable else "a writer"
            raise ValueError(f"The campaign already has {owner}") from error
        # The worker inherits this descriptor and protects its active slot.
        yield lock.fileno()


def _cases(plan, verification):
    if not verification:
        return plan["pairs"]
    selected = [case for case in plan["pairs"] if case["pair_key"] in _VERIFY_KEYS]
    if tuple(case["pair_key"] for case in selected) != _VERIFY_KEYS:
        raise ValueError("The two verification cases differ from the declared schedule")
    return selected


def _git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def _runtime():
    source_providers = (
        "molsysmt",
        "argdigest",
        "depdigest",
        "smonitor",
        "pyunitwizard",
    )
    providers = {}
    for name in (
        "pharmacophoremt",
        *source_providers,
        "rdkit",
        "numpy",
        "networkx",
        "scipy",
    ):
        spec = find_spec(name)
        if spec is None or spec.origin is None:
            raise ValueError(f"The fixed campaign environment requires {name}")
        origin = Path(spec.origin).resolve()
        record = {"entrypoint_sha256": _file_sha(origin)}
        if name == "pharmacophoremt":
            if origin.parent != ROOT / name:
                raise ValueError(
                    "The campaign must load PharmacophoreMT from its checkout"
                )
            record["generated_version_sha256"] = _file_sha(
                origin.with_name("_version.py")
            )
        else:
            record["version"] = version(name)
        if name in source_providers and (origin.parent.parent / ".git").exists():
            record["source"] = _git(origin.parent, "rev-parse", "HEAD").decode().strip()
            record["tracked_diff_sha256"] = _sha(
                _git(
                    origin.parent, "diff", "--binary", "HEAD", "--", str(origin.parent)
                )
            )
        if name == "molsysmt":
            binaries = sorted(origin.parent.glob("_rust*.so"))
            record["native_sha256"] = {path.name: _file_sha(path) for path in binaries}
        providers[name] = record
    code = (
        "devtools/feature_reuse_campaign.py",
        "devtools/feature_reuse_pilot.py",
        "devtools/feature_reuse_plan.py",
        "devtools/feature_reuse_native_qualification.py",
        "phmt_test_support/feature_reuse_experiment.py",
    )
    return {
        "host": os.uname().nodename,
        "architecture": os.uname().machine,
        "python": sys.version,
        "executable_sha256": _file_sha(Path(sys.executable).resolve()),
        "source": _git(ROOT, "rev-parse", "HEAD").decode().strip(),
        "package_diff_sha256": _sha(
            _git(ROOT, "diff", "--binary", "HEAD", "--", "pharmacophoremt")
        ),
        "driver_sha256": {name: _file_sha(ROOT / name) for name in code},
        "providers": providers,
    }


def _managed_scope(budget):
    membership = Path("/proc/self/cgroup").read_text().strip()
    if not membership.startswith("0::/") or membership == "0::/":
        raise ValueError("Use a dedicated managed cgroup v2 for the campaign")
    group = Path("/sys/fs/cgroup") / membership.removeprefix("0::/")
    controls = {
        name: (group / name).read_text().strip()
        for name in (
            "memory.max",
            "memory.swap.max",
            "memory.oom.group",
            "pids.max",
            "cpu.max",
        )
    }
    expected = {
        "memory.max": str(budget["memory_bytes"]),
        "memory.swap.max": str(budget["swap_bytes"]),
        "memory.oom.group": "1",
        "pids.max": str(budget["max_tasks"]),
    }
    quota, period = controls["cpu.max"].split()
    affinity = sorted(os.sched_getaffinity(0))
    if (
        any(controls[name] != value for name, value in expected.items())
        or not quota.isdecimal()
        or int(quota) != int(period) * budget["logical_cpus"]
        or len(affinity) != budget["logical_cpus"]
        or os.getpriority(os.PRIO_PROCESS, 0) != budget["nice"]
        or subprocess.check_output(
            ["ionice", "-p", str(os.getpid())], text=True
        ).strip()
        != "idle"
        or any(
            resource.getrlimit(kind) != (-1, -1)
            for kind in (resource.RLIMIT_AS, resource.RLIMIT_DATA)
        )
    ):
        raise ValueError(
            "Actual campaign process limits differ from the fixed declaration"
        )
    child_code = (
        "import json, os; from pathlib import Path; "
        "print(json.dumps([Path('/proc/self/cgroup').read_text().strip(), "
        "sorted(os.sched_getaffinity(0))]))"
    )
    child = json.loads(
        subprocess.check_output([sys.executable, "-IB", "-c", child_code], timeout=5)
    )
    if child != [membership, affinity]:
        raise ValueError("The child did not inherit the campaign scope")
    before = snapshot(group)
    sleep(0.5)
    after = snapshot(group)
    healthy(after, budget["memory_bytes"])
    if before["swap_pages"] != after["swap_pages"]:
        raise ValueError("Host swap activity deferred campaign admission")
    return group, {
        "cgroup": membership,
        "limits": controls,
        "affinity": affinity,
        "backend_threads": budget["backend_threads"],
    }


def _stop_owned(process):
    if process.poll() is None:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    return process.wait()


def _launch(slot, directory, input_root, group, scope, budget, writer):
    args = [
        "/usr/bin/time",
        "-o",
        str(directory / "process.time"),
        "-f",
        "elapsed_seconds=%e user_cpu_seconds=%U system_cpu_seconds=%S max_rss_kib=%M exit=%x",
        sys.executable,
        "-IB",
        "-m",
        "devtools.feature_reuse_pilot",
        slot["arm"],
        str(input_root),
        str(directory),
        "--timed",
        "--pair",
        slot["pair_key"],
    ]
    environment = dict(
        os.environ, **dict.fromkeys(THREADS, str(budget["backend_threads"]))
    )
    observed = [snapshot(group)]
    deadline = monotonic() + budget["arm_wall_seconds"]
    status, reason, exit_code, suspend = "failed", None, None, False
    with (directory / "process.log").open("xb") as log:
        try:
            with subprocess.Popen(
                args,
                cwd=ROOT,
                env=environment,
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=subprocess.STDOUT,
                start_new_session=True,
                pass_fds=(writer,),
            ) as process:
                try:
                    while True:
                        remaining = deadline - monotonic()
                        if remaining <= 0:
                            status, reason = (
                                "timed_out",
                                "The declared arm wall limit was reached",
                            )
                            exit_code = _stop_owned(process)
                            break
                        try:
                            exit_code = process.wait(timeout=min(2, remaining))
                            status = "completed" if exit_code == 0 else "failed"
                            break
                        except subprocess.TimeoutExpired:
                            current = snapshot(group)
                            observed.append(current)
                            healthy(current, budget["memory_bytes"])
                            swaps = sum(
                                current["swap_pages"][key]
                                - observed[0]["swap_pages"][key]
                                for key in ("pswpin", "pswpout")
                            )
                            if swaps > 65536:
                                raise RuntimeError(
                                    "Sustained host swap activity stopped the arm"
                                )
                except (KeyboardInterrupt, RuntimeError, OSError) as error:
                    exit_code = _stop_owned(process)
                    status, reason, suspend = (
                        "interrupted",
                        str(error) or type(error).__name__,
                        True,
                    )
        except OSError as error:
            reason, suspend = str(error), True
    observed.append(snapshot(group))
    elapsed_path = directory / "process.time"
    return {
        "status": status,
        "exit": exit_code,
        "reason": reason,
        "scope": scope,
        "observations": observed,
        "unit_peaks_so_far": {
            name: int((group / name).read_text())
            for name in ("memory.peak", "memory.swap.peak", "pids.peak")
        },
        "command_resources": elapsed_path.read_text().strip()
        if elapsed_path.exists()
        else None,
    }, suspend


def _slots(cases):
    return [
        {"pair_key": case["pair_key"], "arm": arm}
        for case in cases
        for arm in case["arm_order"]
    ]


def _arm_dir(output, index):
    return output / "arms" / f"{index:03d}"


def _receipts(output, slots):
    paths = sorted((output / "arms").iterdir())
    if paths != [_arm_dir(output, index) for index in range(len(paths))] or len(
        paths
    ) > len(slots):
        raise ValueError("Campaign attempts must be an ordered prefix of its schedule")
    receipts = []
    for path, slot in zip(paths, slots):
        started, terminal = path / "started.json", path / "terminal.json"
        if started.exists() and _read(started)["slot"] != slot:
            raise ValueError("Saved arm start belongs to a different schedule position")
        if terminal.exists():
            body = _read(terminal)
            if body.pop("receipt_sha256") != _record_sha(body):
                raise ValueError(f"Saved terminal receipt changed at {path}")
            if not started.exists() or body["slot"] != slot:
                raise ValueError(
                    "Saved arm receipt belongs to a different schedule position"
                )
            if body["status"] == "completed" and body["native_sha256"] != _file_sha(
                path / f"{slot['arm']}.json"
            ):
                raise ValueError(f"Saved native arm changed at {path}")
            receipts.append(body)
        else:
            receipts.append(
                {
                    "slot": slot,
                    "status": "interrupted",
                    "exit": None,
                    "reason": "The reserved arm has no terminal receipt",
                }
            )
    return receipts


def _stats(values):
    return (
        {"min": min(values), "median": median(values), "max": max(values)}
        if values
        else None
    )


def _stratum(cid, workload, group):
    observed = []
    for row in group:
        if row["status"] == "equivalent":
            costs = {
                arm: row["comparison"]["timing"][arm]["total"]
                for arm in ("fresh", "reused")
            }
            observed.append(
                {
                    "pair_key": row["pair_key"],
                    "arm_order": row["arm_order"],
                    **costs,
                    "fresh_minus_reused": {
                        clock: costs["fresh"][clock] - costs["reused"][clock]
                        for clock in ("wall_ns", "cpu_ns")
                    },
                }
            )
    totals = {
        measure: {
            clock: _stats([sample[measure][clock] for sample in observed])
            for clock in ("wall_ns", "cpu_ns")
        }
        for measure in ("fresh", "reused", "fresh_minus_reused")
    }
    return {
        "cid": cid,
        "workload": workload,
        "planned_pairs": len(group),
        "outcomes": dict(Counter(row["status"] for row in group)),
        "equivalent_samples": observed,
        "work_totals_ns": totals,
    }


def _summary(output, manifest, cases, receipts, plan, raw, verified):
    rows = []
    strata = defaultdict(list)
    for index, case in enumerate(cases):
        arms = receipts[2 * index : 2 * index + 2]
        row = {**case, "arms": arms, "status": "incomplete" if arms else "pending"}
        if len(arms) == 2 and all(arm["status"] == "completed" for arm in arms):
            native = {
                record["slot"]["arm"]: _read(
                    _arm_dir(output, 2 * index + offset)
                    / f"{record['slot']['arm']}.json"
                )
                for offset, record in enumerate(arms)
            }
            binding = _binding(plan, raw, verified, pair=case)
            try:
                comparison = _compare(
                    plan,
                    binding,
                    native["fresh"],
                    native["reused"],
                    require_pilot_fit=False,
                )
                if comparison["timed_samples"] != 1:
                    raise ValueError("Both scheduled arms must have timing evidence")
            except (KeyError, TypeError, ValueError) as error:
                row.update(status="ineligible", reason=str(error))
            else:
                comparison["timing"]["included_in_schedule"] = (
                    manifest["scope"] == "schedule"
                )
                row.update(status="equivalent", comparison=comparison)
        rows.append(row)
        strata[(case["cid"], case["workload"])].append(row)

    return {
        "schema": _REPORT_SCHEMA,
        "scope": manifest["scope"],
        "manifest_sha256": _record_sha(manifest),
        "planned_pairs": len(cases),
        "planned_arms": 2 * len(cases),
        "started_arms": len(receipts),
        "arm_outcomes": {
            **Counter(arm["status"] for arm in receipts),
            "pending": 2 * len(cases) - len(receipts),
        },
        "pair_outcomes": dict(Counter(row["status"] for row in rows)),
        "pairs": rows,
        "strata": [_stratum(*key, group) for key, group in sorted(strata.items())],
    }


def _inspect(output):
    raw = _PLAN.read_bytes()
    plan = json.loads(raw)
    validate_plan(plan)
    with _campaign_lock(output, writable=False):
        manifest = _read(output / "manifest.json")
        if manifest["schema"] != _MANIFEST_SCHEMA or manifest["scope"] not in (
            "verification",
            "schedule",
        ):
            raise ValueError("Unrecognized feature-reuse campaign manifest")
        cases = _cases(plan, manifest["scope"] == "verification")
        inputs = [
            {"cid": row["cid"], **row["snapshot"]} for row in plan["source_records"]
        ]
        if (
            manifest["plan_sha256"] != _sha(raw)
            or _canonical(manifest["cases"]) != _canonical(cases)
            or _canonical(manifest["inputs"]) != _canonical(inputs)
        ):
            raise ValueError("The archived campaign differs from the fixed declaration")
        receipts = _receipts(output, _slots(cases))
        report = _summary(output, manifest, cases, receipts, plan, raw, inputs)
        saved_path = output / "report.json"
        status = "missing"
        if saved_path.exists():
            saved = _read(saved_path)
            if (
                saved["schema"] != _REPORT_SCHEMA
                or saved["manifest_sha256"] != report["manifest_sha256"]
            ):
                raise ValueError(
                    "Saved report belongs to a different campaign manifest"
                )
            status = (
                "current" if _canonical(saved) == _canonical(report) else "outdated"
            )
    fields = (
        "scope",
        "manifest_sha256",
        "planned_pairs",
        "planned_arms",
        "started_arms",
        "arm_outcomes",
        "pair_outcomes",
        "strata",
    )
    return {
        "schema": _REVIEW_SCHEMA,
        "source": manifest["runtime"]["source"],
        "plan_sha256": manifest["plan_sha256"],
        "saved_report": status,
        **{key: report[key] for key in fields},
        "pairs": [
            {key: row[key] for key in ("pair_key", "status", "reason") if key in row}
            for row in report["pairs"]
        ],
    }


def _retain_arm(path, slot, record):
    if record["status"] == "completed":
        worker_file = path / f"{slot['arm']}.json"
        try:
            worker_bytes = worker_file.read_bytes()
            worker = json.loads(worker_bytes)
            if (
                worker["binding"]["pair_key"] != slot["pair_key"]
                or worker["arm"] != slot["arm"]
            ):
                raise ValueError("Worker result belongs to a different arm")
        except (KeyError, TypeError, ValueError, OSError) as error:
            record.update(status="failed", reason=str(error))
        else:
            record["native_sha256"] = _sha(worker_bytes)
    terminal = {**record, "slot": slot}
    _save(path / "terminal.json", {**terminal, "receipt_sha256": _record_sha(terminal)})


def _execute(output, manifest, cases, plan, raw, verified, launch, max_arms, *, admit):
    slots = _slots(cases)
    receipts = _receipts(output, slots)
    next_index = len(receipts)
    stop_index = (
        len(slots) if max_arms is None else min(len(slots), next_index + max_arms)
    )
    suspended = False
    try:
        for index in range(next_index, stop_index):
            admit()
            slot, path = slots[index], _arm_dir(output, index)
            path.mkdir()
            _save(
                path / "started.json",
                {"slot": slot, "started": datetime.now(timezone.utc).isoformat()},
            )
            record, suspended = launch(slot, path)
            _retain_arm(path, slot, record)
            print(
                f"{index + 1}/{len(slots)} {slot['pair_key']} {slot['arm']} {record['status']}",
                flush=True,
            )
            if suspended:
                break
    finally:
        receipts = _receipts(output, slots)
        report = _summary(output, manifest, cases, receipts, plan, raw, verified)
        _save(output / "report.json", report)
    return report, suspended


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot_root", type=Path, nargs="?")
    parser.add_argument(
        "output",
        type=Path,
        nargs="?",
        help="new campaign directory, or existing directory with --resume",
    )
    parser.add_argument(
        "--inspect", type=Path, metavar="CAMPAIGN", help="review the saved campaign"
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="run the two fixed opposite-order controls",
    )
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--max-arms", type=int, help="pause after this many new arms")
    args = parser.parse_args(argv)
    try:
        if args.inspect is not None:
            if (
                args.snapshot_root is not None
                or args.output is not None
                or args.verify
                or args.resume
                or args.max_arms is not None
            ):
                raise ValueError("Use --inspect with a saved campaign directory only")
            print(
                json.dumps(
                    _inspect(args.inspect), indent=2, sort_keys=True, allow_nan=False
                )
            )
            return 0
        if args.snapshot_root is None or args.output is None:
            raise ValueError("Execution requires the snapshot root and campaign output")
        if args.max_arms is not None and args.max_arms < 1:
            raise ValueError("The arm limit must be a positive integer")
        root, output = args.snapshot_root.resolve(), args.output.resolve()
        raw = _PLAN.read_bytes()
        plan = json.loads(raw)
        verified = verify_inputs(plan, snapshot_root=root)
        cases = _cases(plan, args.verify)
        budget = plan["execution_admission"]
        group, scope = _managed_scope(budget)
        manifest = {
            "schema": _MANIFEST_SCHEMA,
            "scope": "verification" if args.verify else "schedule",
            "plan_sha256": _sha(raw),
            "cases": cases,
            "runtime": _runtime(),
            "inputs": [
                {key: row[key] for key in ("cid", "bytes", "sha256")}
                for row in verified
            ],
        }
        if not args.resume:
            output.mkdir(mode=0o700)
        with _campaign_lock(output, writable=True) as writer:
            request = output / "manifest.json"
            if args.resume:
                if _canonical(_read(request)) != _canonical(manifest):
                    raise ValueError(
                        "The campaign manifest differs in schedule, runtime or input identity"
                    )
            else:
                (output / "arms").mkdir()
                _save(request, manifest)

            def launch(slot, path):
                return _launch(slot, path, root, group, scope, budget, writer)

            def admit():
                healthy(snapshot(group), budget["memory_bytes"])
                verify_inputs(plan, snapshot_root=root)

            report, suspended = _execute(
                output,
                manifest,
                cases,
                plan,
                raw,
                verified,
                launch,
                args.max_arms,
                admit=admit,
            )
        print(
            json.dumps(
                {
                    key: report[key]
                    for key in (
                        "scope",
                        "planned_pairs",
                        "started_arms",
                        "pair_outcomes",
                    )
                }
            )
        )
        failed = (
            any(
                status not in ("completed", "pending")
                for status in report["arm_outcomes"]
            )
            or "ineligible" in report["pair_outcomes"]
        )
        return int(suspended or failed)
    except (
        KeyError,
        OSError,
        RuntimeError,
        TypeError,
        ValueError,
        subprocess.SubprocessError,
    ) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
