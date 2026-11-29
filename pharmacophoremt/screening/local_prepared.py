"""Bounded local execution of a reviewed native prepared run.

The sidecar files coordinate one worker and its caller. Native
PreparedScreeningRun owns the database, science, and recovery.
"""

import json
import os
import re
import stat
import subprocess
import sys
from contextlib import closing, contextmanager, nullcontext
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from shutil import rmtree
from tempfile import TemporaryDirectory
from threading import Lock
from uuid import uuid4

from argdigest import DigestConfig, FunctionContract, arg_digest

from pharmacophoremt._private.arg_digestion.screening_run import SKIP_CONTROL
from pharmacophoremt_results import ScreeningRunView, canonical_json

from .prepared_runs import (
    PreparedRunPlan,
    PreparedScreeningRun,
    build_prepared_run_plan,
)
from .prepared_screening import PreparedInput

CONTRACTS = [
    FunctionContract(
        caller=f"{__name__}.LocalPreparedScreeningRun.{name}", admits="signature"
    )
    for name in (
        "__init__",
        "from_pubchem3d_pilot",
        "review",
        "progress",
        "start",
        "stop",
        "open_results",
        "read_pose_input",
    )
]
_CONFIG = DigestConfig(
    argument_digestion=False,
    standardizer=None,
    function_source=__name__,
    contract_owner="definition",
)

_MAX_INPUTS = 32
_MAX_INPUT_BYTES = 8 * 1024**2
_MAX_TEXT_BYTES = 2 * 1024**2
_LIMITS = {"memory_mib": 2048, "cpu_seconds": 60, "wall_seconds": 180, "file_mib": 128}
_MAX_SEEDED_TRIALS = 10_000
_METHOD_ERROR = (
    "The local worker supports placed screening and rigid seeded_hit with "
    f"at most {_MAX_SEEDED_TRIALS:,} trials per input on Linux."
)
_KEYS = ("work_key", "source_key", "occurrence_key")
_LAUNCH_LOCK = Lock()
_WORKER = None
_WORKER_BOOTSTRAP = """
import os, resource, signal, sys
def cap(kind, maximum, extra=0):
    soft, hard = resource.getrlimit(kind)
    requested = min(maximum, soft) if soft != resource.RLIM_INFINITY else maximum
    ceiling = requested + extra
    if hard != resource.RLIM_INFINITY:
        ceiling = min(ceiling, hard)
    resource.setrlimit(kind, (min(requested, ceiling), ceiling))
os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
os.nice(10)
cap(resource.RLIMIT_AS, int(sys.argv[3]))
cap(resource.RLIMIT_CPU, int(sys.argv[4]), 1)
cap(resource.RLIMIT_FSIZE, int(sys.argv[6]))
signal.alarm(int(sys.argv[5]))
sys.path.insert(0, sys.argv[7])
from pharmacophoremt.screening.local_prepared import _run_worker
_run_worker(sys.argv[1], sys.argv[2])
"""


def _bytes(path, limit=_MAX_TEXT_BYTES):
    if not stat.S_ISREG(path.stat().st_mode):
        raise ValueError(f"Expected a regular file at {path.name!r}.")
    with path.open("rb") as stream:
        value = stream.read(limit + 1)
    if len(value) > limit:
        raise ValueError(
            f"{path.name!r} exceeds the {limit // 1024} KiB local-run limit."
        )
    return value


def _hash(raw):
    return sha256(raw).hexdigest()


def _json_bytes(value):
    return canonical_json(value).encode("utf-8")


def _write_json(path, value):
    temporary = path.with_name(path.name + "." + uuid4().hex)
    try:
        temporary.write_bytes(_json_bytes(value))
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def _timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _work_manifest(records):
    return b"".join(
        _json_bytes({key: row[key] for key in _KEYS}) + b"\n" for row in records
    )


def _input_file(directory, index):
    return directory / "inputs" / f"{index:03d}.h5msm"


def _read_input(directory, index, record):
    raw = _bytes(_input_file(directory, index), _MAX_INPUT_BYTES)
    if _hash(raw) != record["sha256"]:
        raise ValueError(
            f"Prepared source snapshot changed for {record['work_key']!r}."
        )
    return raw


def _bound_run_id(request):
    fields = {key: value for key, value in request.items() if key != "run_id"}
    return "local:" + _hash(_json_bytes(fields))


def _declared_identity(record):
    digest, size = record.get("sha256"), record.get("bytes")
    if (
        not isinstance(digest, str)
        or re.fullmatch(r"[0-9a-f]{64}", digest) is None
        or type(size) is not int
        or not 1 <= size <= _MAX_INPUT_BYTES
    ):
        raise ValueError("A file identity requires a SHA-256 and a bounded byte count.")
    return {"sha256": digest, "bytes": size}


def _validate_records(records, *, attached):
    if not isinstance(records, (list, tuple)) or not 1 <= len(records) <= _MAX_INPUTS:
        raise ValueError(
            f"Supply between 1 and {_MAX_INPUTS} prepared H5MSM work records."
        )
    seen = set()
    field = "sha256" if attached else "path"
    required = {*_KEYS, field}
    admitted = [required] if attached else [required, required | {"sha256", "bytes"}]
    for row in records:
        if not isinstance(row, dict) or set(row) not in admitted:
            raise ValueError(
                f"Each work record requires work_key, source_key, occurrence_key and {field}. "
                "Supplied file identities need both sha256 and bytes."
            )
        if "bytes" in row:
            _declared_identity(row)
        if any(
            not isinstance(row[key], str) or not row[key].strip() or len(row[key]) > 256
            for key in _KEYS
        ):
            raise ValueError(
                "Work identities must be nonempty strings of up to 256 characters."
            )
        if row["work_key"] in seen:
            raise ValueError("Each prepared work item needs a unique work key.")
        seen.add(row["work_key"])


def _create_request(directory, plan, records, name):
    if not isinstance(plan, PreparedRunPlan):
        raise TypeError("Supply the native PreparedRunPlan built for these records.")
    _validate_records(records, attached=False)
    if name is not None and (
        not isinstance(name, str) or not name.strip() or len(name) > 200
    ):
        raise ValueError("The run name must contain 1–200 characters.")
    context = plan.context_json.encode("utf-8")
    if len(context) > _MAX_TEXT_BYTES:
        raise ValueError("The reviewed recipe is too large for a local prepared run.")

    # Publish a new private run directory without replacing caller data.
    directory.mkdir(mode=0o700)
    try:
        (directory / "inputs").mkdir()
        inputs = []
        for index, row in enumerate(records):
            source = Path(row["path"])
            if source.suffix.lower() != ".h5msm":
                raise ValueError("Supply local prepared .h5msm snapshots.")
            raw = _bytes(source, _MAX_INPUT_BYTES)
            digest = _hash(raw)
            if "bytes" in row and (digest, len(raw)) != (row["sha256"], row["bytes"]):
                raise ValueError(
                    f"Prepared snapshot identity changed for {row['work_key']!r}."
                )
            _input_file(directory, index).write_bytes(raw)
            inputs.append({**{key: row[key] for key in _KEYS}, "sha256": digest})
        (directory / "query.json").write_bytes(plan.query_bytes)
        (directory / "context.json").write_bytes(context)
        (directory / "manifest.jsonl").write_bytes(_work_manifest(inputs))
        (directory / "worker.lock").touch()
        request = {
            "version": 2,
            "nonce": uuid4().hex,
            "name": name or directory.name,
            "query_sha256": _hash(plan.query_bytes),
            "context_sha256": _hash(context),
            "inputs": inputs,
        }
        request["run_id"] = _bound_run_id(request)
        _write_json(directory / "request.json", request)
    except BaseException:
        rmtree(directory)
        raise


def _load_request(directory):
    request = json.loads(_bytes(directory / "request.json"))
    if not isinstance(request, dict) or request.get("version") not in (1, 2):
        raise ValueError("Unsupported local prepared-run request.")
    if (
        not {"run_id", "name", "inputs", "query_sha256", "context_sha256"}
        <= request.keys()
    ):
        raise ValueError("The local prepared-run request is incomplete.")
    if request["version"] == 2 and request.get("run_id") != _bound_run_id(request):
        raise ValueError(
            "The local request no longer matches its captured run identity."
        )
    records = request["inputs"]
    _validate_records(records, attached=True)
    query = _bytes(directory / "query.json")
    context = _bytes(directory / "context.json")
    if (
        _hash(query) != request["query_sha256"]
        or _hash(context) != request["context_sha256"]
    ):
        raise ValueError("The original query or execution recipe has changed.")
    if _work_manifest(records) != _bytes(directory / "manifest.jsonl"):
        raise ValueError("The original ordered work manifest has changed.")
    return request, PreparedRunPlan(query, context.decode("utf-8"))


def _available_memory():
    with open("/proc/meminfo", encoding="ascii") as source:
        values = {
            key: int(line.split()[1]) * 1024
            for line in source
            if (key := line.split(":", 1)[0]) in {"MemTotal", "MemAvailable"}
        }
    return values["MemAvailable"], values["MemTotal"]


def _memory_available(*, launching=False):
    free, total = _available_memory()
    budget = _LIMITS["memory_mib"] * 1024**2 if launching else 0
    return free - budget >= total * 0.2


@contextmanager
def _worker_ownership(directory):
    import fcntl

    with (directory / "worker.lock").open("rb+") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            yield None
        else:
            # A launched worker inherits this open file description.
            yield lock


def _active(directory):
    if sys.platform != "linux":
        return False
    with _worker_ownership(directory) as lock:
        return lock is None


def _progress(directory):
    path = directory / "progress.json"
    try:
        return json.loads(_bytes(path))
    except FileNotFoundError:
        return {"phase": "ready", "confirmed": None, "updated_at": None}


def _stop_requested(directory, launch):
    try:
        return _bytes(directory / "stop.json") == _json_bytes(launch)
    except FileNotFoundError:
        return False


def _bounded_method(plan):
    execution = plan.context["execution"]
    if execution["screening_method"] == "placed":
        return True
    options = execution["constructor_options"]
    trials = options.get("max_trials")
    return (
        execution["screening_method"] == "rigid"
        and options.get("search_method") == "seeded_hit"
        and execution["score_method"] == "seeded_hit"
        and type(trials) is int
        and 1 <= trials <= _MAX_SEEDED_TRIALS
    )


class LocalPreparedScreeningRun:
    """Control one persisted prepared-screening request in a bounded Linux worker.

    Supply a native plan and an ordered sequence of records to create a fresh
    directory. Each record contains ``path``, ``work_key``, ``source_key`` and
    ``occurrence_key``. Paths lead to self-contained local H5MSM snapshots.
    An optional pair ``sha256`` and ``bytes`` checks the bytes during capture.
    Opening an existing directory recovers the same request and progress.
    The caller owns the run directory and opts in to local execution.
    """

    @arg_digest.map(config=_CONFIG, skip_digestion=SKIP_CONTROL)
    def __init__(
        self,
        directory,
        *,
        plan=None,
        records=None,
        name=None,
        local_execution=False,
        skip_digestion=False,
    ):
        if not isinstance(local_execution, bool):
            raise TypeError("Local execution must be True or False.")
        self.directory = Path(directory).resolve()
        if plan is None and records is None:
            if name is not None:
                raise ValueError("The attached run retains its saved name.")
        elif plan is None or records is None:
            raise ValueError(
                "Create a run with both its reviewed plan and prepared records."
            )
        else:
            _create_request(self.directory, plan, records, name)
        request, self.plan = _load_request(self.directory)
        self.id = request["run_id"]
        self.name = request["name"]
        self.work_count = len(request["inputs"])
        self.request_hash = _hash(_json_bytes(request))
        self.manifest_hash = _hash(_work_manifest(request["inputs"]))
        self._work_items = tuple(
            {key: row[key] for key in _KEYS} for row in request["inputs"]
        )
        self.local_execution = local_execution

    @classmethod
    @arg_digest.map(config=_CONFIG, skip_digestion=SKIP_CONTROL)
    def from_pubchem3d_pilot(
        cls,
        directory,
        snapshot_manifest,
        query_path,
        *,
        max_trials=_MAX_SEEDED_TRIALS,
        local_execution=False,
        skip_digestion=False,
    ):
        """Capture the fixed local PubChem3D capsule and exact native query file.

        The capsule supplies all three snapshots in the producer's relative
        layout. The plan uses rigid ``seeded_hit`` on frame 0 of the reference
        chemical state. Preparation provenance comes from the saved manifest.
        """
        from ._pubchem3d_pilot import _pilot_inputs

        if type(max_trials) is not int or not 1 <= max_trials <= _MAX_SEEDED_TRIALS:
            raise ValueError(f"Choose 1–{_MAX_SEEDED_TRIALS:,} trials per conformer.")
        records, compatibility = _pilot_inputs(snapshot_manifest)
        plan = build_prepared_run_plan(
            query_path,
            compatibility=compatibility,
            screening_method="rigid",
            score_method="seeded_hit",
            constructor_options={
                "search_method": "seeded_hit",
                "max_trials": max_trials,
            },
            evaluation_options={"structure_index": 0, "chemical_state": "reference"},
        )
        return cls(
            directory,
            plan=plan,
            records=records,
            name="PubChem3D pilot",
            local_execution=local_execution,
        )

    @property
    def result_path(self):
        """Path reserved for the native SQLite result database."""
        return self.directory / "results.sqlite3"

    @arg_digest.map(config=_CONFIG, skip_digestion=SKIP_CONTROL)
    def review(self, *, skip_digestion=False):
        """Describe the frozen plan, manifest, input identities and worker limits."""
        description = self.plan.describe()
        return {
            **description,
            "name": self.name,
            "run_id": self.id,
            "work_count": self.work_count,
            "manifest_sha256": self.manifest_hash,
            "work_items": [dict(row) for row in self._work_items],
            "destination": str(self.result_path),
            "local_execution": self._can_execute(),
            "limits": {"cpu_count": 1, "numeric_threads": 1, **_LIMITS},
        }

    def _can_execute(self):
        return (
            self.local_execution
            and sys.platform == "linux"
            and _bounded_method(self.plan)
        )

    @arg_digest.map(config=_CONFIG, skip_digestion=SKIP_CONTROL)
    def progress(self, *, skip_digestion=False):
        """Read published confirmation counts and worker state without SQLite."""
        if _WORKER is not None:
            _WORKER.poll()
        running = _active(self.directory)
        state = _progress(self.directory)
        if running and _stop_requested(self.directory, state.get("launch")):
            state["phase"] = "stopping"
        elif not running and state["phase"] in {"starting", "running", "stopping"}:
            state["phase"] = "interrupted"
            state["message"] = (
                "The worker exited before publishing a terminal status. The native run can be reopened."
            )
        return {
            **state,
            "run_id": self.id,
            "work_count": self.work_count,
            "active": running,
            "saved": self.result_path.is_file(),
        }

    @arg_digest.map(config=_CONFIG, skip_digestion=SKIP_CONTROL)
    def start(self, *, max_confirmations=None, skip_digestion=False):
        """Start or resume the reviewable work in a separate bounded process."""
        global _WORKER

        if not self._can_execute():
            raise RuntimeError(
                f"This run needs an authorized execution route. {_METHOD_ERROR}"
            )
        if max_confirmations is not None and (
            type(max_confirmations) is not int
            or not 1 <= max_confirmations <= _MAX_INPUTS
        ):
            raise ValueError(
                f"Confirm between 1 and {_MAX_INPUTS} work items per pass."
            )
        directory = self.directory
        with _LAUNCH_LOCK:
            if _WORKER is not None and _WORKER.poll() is None:
                raise RuntimeError(
                    "A local prepared-screening worker is already active."
                )
            if not _memory_available(launching=True):
                raise RuntimeError(
                    "The local worker needs more available memory. Try again when the reserve is clear."
                )
            with _worker_ownership(directory) as lock:
                if lock is None:
                    raise RuntimeError("This run already has an active worker.")
                state = _progress(directory)
                if state["phase"] == "complete":
                    raise ValueError("All work is confirmed. Open the saved results.")
                launch = uuid4().hex
                settings = {
                    "launch": launch,
                    "max_confirmations": max_confirmations,
                    "request_hash": self.request_hash,
                }
                state.update(
                    phase="starting", launch=launch, updated_at=_timestamp(), message=""
                )
                _write_json(directory / "progress.json", state)
                try:
                    env = {
                        **os.environ,
                        **dict.fromkeys(
                            (
                                "OMP_NUM_THREADS",
                                "OPENBLAS_NUM_THREADS",
                                "MKL_NUM_THREADS",
                                "NUMEXPR_NUM_THREADS",
                                "BLIS_NUM_THREADS",
                            ),
                            "1",
                        ),
                    }
                    with (directory / "worker.log").open("ab") as log:
                        _WORKER = subprocess.Popen(
                            [
                                sys.executable,
                                "-B",
                                "-c",
                                _WORKER_BOOTSTRAP,
                                str(directory),
                                canonical_json(settings),
                                str(_LIMITS["memory_mib"] * 1024**2),
                                str(_LIMITS["cpu_seconds"]),
                                str(_LIMITS["wall_seconds"]),
                                str(_LIMITS["file_mib"] * 1024**2),
                                str(Path(__file__).resolve().parents[2]),
                            ],
                            stdin=subprocess.DEVNULL,
                            stdout=log,
                            stderr=subprocess.STDOUT,
                            env=env,
                            pass_fds=(lock.fileno(),),
                            start_new_session=True,
                        )
                except OSError as error:
                    state.update(phase="failed", message=str(error)[:600])
                    _write_json(directory / "progress.json", state)
                    raise
        return self.progress()

    @arg_digest.map(config=_CONFIG, skip_digestion=SKIP_CONTROL)
    def stop(self, *, skip_digestion=False):
        """Request that the current worker stop at a confirmation boundary."""
        state = self.progress()
        if state["active"] and state.get("launch") is not None:
            _write_json(self.directory / "stop.json", state["launch"])
        return self.progress()

    @arg_digest.map(config=_CONFIG, skip_digestion=SKIP_CONTROL)
    def open_results(self, *, skip_digestion=False):
        """Return a context manager for the verified native reader after worker exit."""
        return self._open_results()

    @contextmanager
    def _open_results(self):
        ownership = (
            _worker_ownership(self.directory)
            if sys.platform == "linux"
            else nullcontext(True)
        )
        with ownership as held:
            if held is None:
                raise RuntimeError(
                    "Wait for the native writer to close before reading this run."
                )
            path = self.result_path
            if not path.is_file():
                raise ValueError("This run has no saved native database yet.")
            with ScreeningRunView.open(path) as reader:
                self._check_result_binding(reader.configuration)
                yield reader

    def _check_result_binding(self, configuration):
        if (
            configuration["run_id"] != self.id
            or configuration["query_sha256"] != _hash(self.plan.query_bytes)
            or configuration["manifest_sha256"] != self.manifest_hash
            or canonical_json(configuration["context"]) != self.plan.context_json
        ):
            raise ValueError("The saved database does not belong to this reviewed run.")

    @arg_digest.map(config=_CONFIG, skip_digestion=SKIP_CONTROL)
    def read_pose_input(self, work_key, *, skip_digestion=False):
        """Read one molecular snapshot and its originating work receipt.

        Version 2 local requests bind the ordered input SHA-256 values to the
        native run ID. The returned MolSys is detached. Verify native outcome
        membership with ``open_results`` when using the snapshot with a saved
        result. Version 1 requests can still resume and open results.
        """
        if not isinstance(work_key, str) or not work_key.strip():
            raise ValueError("Choose an exact prepared work key.")
        request, _ = _load_request(self.directory)
        if _hash(_json_bytes(request)) != self.request_hash:
            raise ValueError("The attached request has changed. Review it again.")
        if request["version"] != 2:
            raise ValueError("This older run has no result-bound prepared snapshots.")
        for index, row in enumerate(request["inputs"]):
            if row["work_key"] == work_key:
                break
        else:
            raise ValueError("Unknown prepared work key.")
        raw = _read_input(self.directory, index, row)

        import molsysmt as msm

        with TemporaryDirectory(prefix="phmt-pose-") as directory:
            scratch = Path(directory) / "input.h5msm"
            scratch.write_bytes(raw)
            molecular_system = msm.h5msm.read(str(scratch))
        return {
            "run_id": self.id,
            "work_item": {
                "manifest_ordinal": index,
                **{key: row[key] for key in _KEYS},
            },
            "snapshot": {"sha256": row["sha256"], "bytes": len(raw)},
            "molecular_system": molecular_system,
        }


def _run_worker(directory, settings):
    import resource

    import molsysmt as msm

    directory = Path(directory)
    settings = json.loads(settings)
    launch = settings["launch"]
    maximum = settings["max_confirmations"]
    state = _progress(directory)

    def publish(phase, message=""):
        state.update(phase=phase, updated_at=_timestamp(), message=message)
        state["worker_limits"] = {
            "affinity": sorted(os.sched_getaffinity(0)),
            "address_space_bytes": resource.getrlimit(resource.RLIMIT_AS)[0],
            "cpu_seconds": resource.getrlimit(resource.RLIMIT_CPU)[0],
            "wall_seconds": _LIMITS["wall_seconds"],
            "file_bytes": resource.getrlimit(resource.RLIMIT_FSIZE)[0],
        }
        state["worker_peak_rss_kib"] = resource.getrusage(
            resource.RUSAGE_SELF
        ).ru_maxrss
        _write_json(directory / "progress.json", state)

    def stop_reason():
        if _stop_requested(directory, launch):
            return "Stopped at a confirmation boundary."
        if not _memory_available():
            return "Stopped to preserve the shared memory reserve."
        return None

    try:
        request, plan = _load_request(directory)
        if _hash(_json_bytes(request)) != settings["request_hash"]:
            raise ValueError(
                "The attached request has changed. Review it again before running."
            )
        if not _bounded_method(plan):
            raise ValueError(_METHOD_ERROR)
        outcome_path = directory / "results.sqlite3"
        with TemporaryDirectory(prefix=".prepared-", dir=directory) as temporary:
            # Use checked private copies so the exact prepared bytes remain fixed
            # throughout this pass, including during native lazy iteration.
            scratch = Path(temporary)
            manifest = scratch / "manifest.jsonl"
            manifest.write_bytes(_work_manifest(request["inputs"]))
            for index, row in enumerate(request["inputs"]):
                reason = stop_reason()
                if reason:
                    publish("stopped", reason)
                    return
                raw = _read_input(directory, index, row)
                (scratch / f"{index:03d}.h5msm").write_bytes(raw)

            def inputs():
                for index, row in enumerate(request["inputs"]):
                    yield PreparedInput(
                        **{key: row[key] for key in _KEYS},
                        molecular_system=msm.h5msm.read(
                            str(scratch / f"{index:03d}.h5msm")
                        ),
                    )

            reason = stop_reason()
            if reason:
                publish("stopped", reason)
                return
            options = {"plan": plan, "manifest_path": manifest}
            if not outcome_path.exists():
                staged_database = scratch / "initialized.sqlite3"
                PreparedScreeningRun.create(
                    staged_database, run_id=request["run_id"], **options
                ).close()
                # Publish only a closed, initialized database to the reviewed path.
                os.link(staged_database, outcome_path)
            with PreparedScreeningRun.open(outcome_path, **options) as writer:
                if writer.run_id != request["run_id"]:
                    raise ValueError(
                        "The saved database belongs to a different prepared run."
                    )
                progress = writer.summary()
                state["confirmed"] = progress["counts"]
                publish("running")
                delivered = 0
                with closing(writer.resume(inputs())) as outcomes:
                    while not progress["manifest_work_complete"]:
                        reason = stop_reason()
                        if reason:
                            break
                        if maximum is not None and delivered >= maximum:
                            reason = "Reached the selected confirmation limit."
                            break
                        next(outcomes)
                        delivered += 1
                        progress = writer.summary()
                        state["confirmed"] = progress["counts"]
                        publish("running")
            publish(
                "complete" if progress["manifest_work_complete"] else "stopped",
                reason or "",
            )
    except Exception as error:
        publish("failed", str(error)[:600])
        raise
