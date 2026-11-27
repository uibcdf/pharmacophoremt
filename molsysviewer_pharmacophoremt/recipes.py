"""Portable, read-only recipes for exact saved PharmacophoreMT evidence."""

import json
from contextlib import ExitStack, contextmanager
from copy import deepcopy
from pathlib import Path

from argdigest import DigestConfig, FunctionContract, arg_digest

from pharmacophoremt import screening, validation

from . import source_recipes
from .project import (
    _admit_reference,
    _asset,
    _AssetChanged,
    _binary_identity,
    _exact_run,
    _is_digest,
    _is_file_name,
    _verify_asset,
)

_FORMAT = "pharmacophoremt.viewer-recipe@1"
_LEGACY = "pharmacophoremt.reference-ledger@1"
_NATIVE = "pharmacophoremt.screening-run@1"
_OPTIONS = {
    "page": ({"offset": 0, "limit": 20, "status": None, "source_key": None}, set()),
    "rank": ({"limit": 20}, {"score_method"}),
    "inspect": ({}, {"work_key"}),
    "poses": ({"pose": None}, {"work_key"}),
    "compare": (
        {},
        {"cohort", "baseline", "comparison", "ef_fractions", "bedroc_alpha"},
    ),
}
_CONFIG = DigestConfig(
    argument_digestion=False,
    standardizer=None,
    function_source=__name__,
    contract_owner="definition",
)
CONTRACTS = [
    FunctionContract(caller=f"{__name__}.Recipes.{name}", admits="signature")
    for name in (
        "capture_saved",
        "capture_comparison",
        "capture_source",
        "replay",
        "replay_file",
        "plot_saved_ranking",
    )
]


def _portable_options(operation, options):
    if not isinstance(operation, str) or operation not in _OPTIONS:
        raise ValueError("Unknown saved recipe operation.")
    defaults, required = _OPTIONS[operation]
    if (
        not isinstance(options, dict)
        or not required <= options.keys() <= required | defaults.keys()
    ):
        raise ValueError(f"Invalid options for the {operation!r} recipe.")
    if operation == "poses" and options.get("pose") not in (None, "original", "fitted"):
        raise ValueError("Choose the original or fitted saved pose.")
    return json.loads(json.dumps({**defaults, **options}, allow_nan=False))


def _run_reference(ref):
    if not isinstance(ref, dict):
        raise ValueError("Invalid recipe run reference.")
    fields = {
        key: value
        for key, value in ref.items()
        if key not in {"native_format", "query_sha256", "directory"}
    }
    _admit_reference("run", fields)
    if ref.get("native_format") not in (_LEGACY, _NATIVE) or not _is_digest(
        ref.get("query_sha256")
    ):
        raise ValueError("Invalid native format or query identity in the recipe.")
    if "directory" in ref and not _is_file_name(ref["directory"]):
        raise ValueError("Use a single directory name in a recipe run reference.")


def _admit_recipe(value):
    if isinstance(value, str):
        value = json.loads(value)
    if not isinstance(value, dict) or value.get("format") != _FORMAT:
        raise ValueError("Choose a supported PharmacophoreMT saved recipe.")
    value = deepcopy(value)
    operation = value.get("operation")
    options = _portable_options(operation, value.get("options"))
    fields = {"format", "operation", "options", "runs"}
    if operation == "poses":
        fields.add("prepared")
    if set(value) != fields:
        raise ValueError("The recipe does not match its declared operation.")
    runs = value["runs"]
    roles = {"baseline", "comparison"} if operation == "compare" else {"run"}
    if not isinstance(runs, dict) or set(runs) != roles:
        raise ValueError("The recipe must reference the runs used by its operation.")
    for ref in runs.values():
        _run_reference(ref)
    if operation == "poses":
        prepared = value["prepared"]
        if (
            not isinstance(prepared, dict)
            or set(prepared) != {"file", "request_sha256", "snapshot"}
            or not _is_file_name(prepared["file"])
            or not _is_digest(prepared["request_sha256"])
        ):
            raise ValueError("Invalid prepared request identity in the recipe.")
        snapshot = prepared["snapshot"]
        if (
            not isinstance(snapshot, dict)
            or set(snapshot) != {"bytes", "sha256"}
            or type(snapshot["bytes"]) is not int
            or snapshot["bytes"] <= 0
            or not _is_digest(snapshot["sha256"])
        ):
            raise ValueError("Invalid prepared snapshot identity in the recipe.")
    return {**value, "options": options}


def _receipt(operation, options, runs, **assets):
    return _admit_recipe(
        dict(format=_FORMAT, operation=operation, options=options, runs=runs, **assets)
    )


def _ranking_presentation(ranking):
    fields = ("work_key", "source_key", "occurrence_key", "ranking_score")
    return {
        "summary": ranking["summary"],
        "records": [
            {key: row["outcome"][key] for key in fields} for row in ranking["records"]
        ],
    }


def _check_rank_plot_limit(limit):
    if type(limit) is not int or not 1 <= limit <= 128:
        raise ValueError("Choose between 1 and 128 ranked work items.")


class Recipes:
    """Capture and explicitly replay saved evidence without changing the view."""

    def __init__(self, workspace):
        self._workspace = workspace

    @arg_digest(config=_CONFIG)
    def capture_source(
        self,
        source_path,
        operation,
        *,
        options,
        pharmacophore=None,
        max_source_bytes=None,
        skip_digestion=False,
    ):
        """Capture the current system and run the operation on that exact snapshot.

        Supply a new H5MSM destination and resolved original atom indices,
        structure and state. The supported profiles are ligand, consensus, complex
        and receptor modeling, placed evaluation, rigid or conformer fit,
        and checked pose coverage across a trajectory. Supply the query as a
        model or registered revision for evaluation, fitting and structure scoring.
        Returns ``(recipe, result)`` and publishes the snapshot exclusively
        after successful execution. The receiving view and its scene are unchanged.
        """
        return source_recipes.capture(
            self._workspace,
            source_path,
            operation,
            options,
            pharmacophore,
            max_source_bytes,
        )

    @contextmanager
    def _attached_run(self, attachment_id, max_run_bytes):
        screen = self._workspace.screening
        saved = screen._saved_run(attachment_id)
        path = Path(saved["path"])
        job = saved["job"]
        with _asset(path, max_run_bytes) as (stream, size):
            with screen._open_saved(attachment_id) as reader:
                config = reader.configuration
                ref = {
                    "file": path.name,
                    "run_id": config["run_id"],
                    "query_sha256": config["query_sha256"],
                    "native_format": config["format"],
                    **_binary_identity(stream, size, saved["exact_run"]),
                }
                if job is not None:
                    ref["directory"] = job.directory.name
                yield reader, ref, job

    @arg_digest(config=_CONFIG)
    def capture_saved(
        self,
        attachment_id,
        operation,
        *,
        options=None,
        max_run_bytes=None,
        skip_digestion=False,
    ):
        """Read a saved run and return ``(recipe, result)`` from the same verified read.

        Operations are ``page`` (offset, limit, status, source_key), ``rank``
        (score_method, limit), ``inspect`` (work_key) and ``poses`` (work_key,
        optional pose). A pose recipe requires a result-bound local snapshot.
        """
        if operation == "compare":
            raise ValueError("Use capture_comparison for a paired recipe.")
        return self._capture_saved(attachment_id, operation, options, max_run_bytes)

    def _capture_saved(
        self,
        attachment_id,
        operation,
        options,
        max_run_bytes,
        *,
        scalar_fallback=False,
        expected_run=None,
    ):
        options = _portable_options(operation, {} if options is None else options)
        with self._attached_run(attachment_id, max_run_bytes) as (reader, ref, job):
            if expected_run is not None and ref != expected_run:
                raise ValueError(
                    "The saved run changed since these results were listed."
                )
            result = self._read(operation, options, {"run": reader}, job)
            if operation != "poses":
                recipe = _receipt(operation, options, {"run": ref})
            else:
                recipe = self._pose_recipe(
                    ref, options, job, result, scalar_fallback=scalar_fallback
                )
        return recipe, result

    def _pose_recipe(self, ref, options, job, result, *, scalar_fallback):
        if result["original"] is None and scalar_fallback:
            return _receipt("inspect", {"work_key": options["work_key"]}, {"run": ref})
        self._require_pose(result, options["pose"])
        return _receipt(
            "poses",
            options,
            {"run": ref},
            prepared={
                "file": ref["directory"],
                "request_sha256": job.request_hash,
                "snapshot": result["snapshot"],
            },
        )

    @arg_digest(config=_CONFIG)
    def capture_comparison(
        self,
        cohort,
        baseline,
        comparison,
        *,
        ef_fractions=(0.01, 0.05, 0.1),
        bedroc_alpha=20.0,
        max_run_bytes=None,
        skip_digestion=False,
    ):
        """Read two attached runs and capture their complete paired analysis recipe."""
        if not all(
            isinstance(arm, dict) and "attachment_id" in arm and "run_view" not in arm
            for arm in (baseline, comparison)
        ):
            raise ValueError("Supply two comparison arms with saved attachment IDs.")
        if baseline["attachment_id"] == comparison["attachment_id"]:
            raise ValueError("Choose two distinct saved runs.")
        options = _portable_options(
            "compare",
            {
                "cohort": cohort,
                "ef_fractions": ef_fractions,
                "bedroc_alpha": bedroc_alpha,
                "baseline": {
                    key: value
                    for key, value in baseline.items()
                    if key != "attachment_id"
                },
                "comparison": {
                    key: value
                    for key, value in comparison.items()
                    if key != "attachment_id"
                },
            },
        )
        with ExitStack() as stack:
            runs, readers = {}, {}
            for role, arm in (("baseline", baseline), ("comparison", comparison)):
                reader, runs[role], _ = stack.enter_context(
                    self._attached_run(arm["attachment_id"], max_run_bytes)
                )
                readers[role] = reader
            recipe = _receipt("compare", options, runs)
            result = self._read("compare", options, readers)
        return recipe, result

    @arg_digest(config=_CONFIG)
    def replay_file(
        self,
        path,
        *,
        paths=None,
        max_run_bytes=None,
        max_source_bytes=None,
        skip_digestion=False,
    ):
        """Replay JSON with default asset locations relative to the recipe file."""
        path = Path(path)
        return self.replay(
            path.read_text(encoding="utf-8"),
            base_dir=path.parent,
            paths=paths,
            max_run_bytes=max_run_bytes,
            max_source_bytes=max_source_bytes,
        )

    @arg_digest(config=_CONFIG)
    def replay(
        self,
        recipe,
        *,
        base_dir=".",
        paths=None,
        max_run_bytes=None,
        max_source_bytes=None,
        skip_digestion=False,
    ):
        """Verify the exact files and replay a supported recipe operation.

        Input is a detached recipe mapping or JSON text. ``paths`` can replace
        a named run location (``run``, ``baseline``, ``comparison``) or the
        ``prepared`` directory or ``source`` H5MSM. Returns a detached result or
        unresolved asset diagnostics. Saved recipes read existing evidence.
        Source recipes execute the declared modeling or fitting operation.
        """
        return self._replay(recipe, base_dir, paths, max_run_bytes, max_source_bytes)

    @arg_digest(config=_CONFIG)
    def plot_saved_ranking(
        self,
        recipe,
        *,
        base_dir=".",
        paths=None,
        pose="original",
        max_run_bytes=None,
        skip_digestion=False,
    ):
        """Verify a saved ranking recipe and open its live Viewer score card.

        Supply a recipe mapping or JSON text. Use `paths={"run": ...}` when
        the results file has moved. Each selection verifies the saved run
        again and recovers the requested original or fitted pose when
        available. Returns a card ID and adds no saved-run attachment.
        """
        recipe = _admit_recipe(recipe)
        if recipe["operation"] != "rank":
            raise ValueError("Choose a saved ranking recipe.")
        _check_rank_plot_limit(recipe["options"]["limit"])
        plots = self._workspace.screening._result_plot_service(pose)
        replay = self._replay_saved(
            recipe,
            base_dir,
            {} if paths is None else paths,
            max_run_bytes,
            retain_sources=True,
        )
        if replay["status"] != "replayed":
            asset = replay["assets"][-1]
            detail = asset.get("detail") or asset["status"]
            raise ValueError(f"Could not replay the saved ranking. {detail}")
        return self._plot_replayed_ranking(
            _ranking_presentation(replay["result"]),
            replay["saved_sources"]["run"],
            pose=pose,
            max_run_bytes=max_run_bytes,
            plots=plots,
        )

    def _plot_replayed_ranking(self, ranking, source, *, pose, max_run_bytes, plots):
        screen = self._workspace.screening

        def inspect(work_key):
            return self._capture_replayed_work(source, work_key, max_run_bytes)[1]

        return screen._plot_saved_ranking(
            plots, ranking, inspect, pose=pose, title="Replayed result scores"
        )

    def _replay(
        self, recipe, base_dir, paths, max_run_bytes, max_source_bytes, *, panel=False
    ):
        self._workspace._view()
        if isinstance(recipe, str):
            recipe = json.loads(recipe)
        paths = {} if paths is None else paths
        if isinstance(recipe, dict) and recipe.get("format") == source_recipes.FORMAT:
            return source_recipes.replay(
                self._workspace, recipe, base_dir, paths, max_source_bytes, panel=panel
            )
        recipe = _admit_recipe(recipe)
        if panel:
            self._limit_saved_replay(recipe)
        return self._replay_saved(
            recipe, base_dir, paths, max_run_bytes, retain_sources=panel
        )

    @staticmethod
    def _limit_saved_replay(recipe):
        operation, options = recipe["operation"], recipe["options"]
        if operation in {"page", "rank"} and (
            type(options["limit"]) is not int or options["limit"] > 20
        ):
            raise ValueError(
                "Use Python to replay more than twenty saved results at once."
            )
        if operation == "compare":
            for key, maximum in (("cohort", 256), ("ef_fractions", 10)):
                if not isinstance(options[key], list) or len(options[key]) > maximum:
                    raise ValueError("Use Python for this larger comparison recipe.")

    def _replay_saved(
        self, recipe, base_dir, paths, max_run_bytes, *, retain_sources=False
    ):
        operation = recipe["operation"]
        options, refs = recipe["options"], recipe["runs"]
        assets = []
        report = {
            "status": "unresolved",
            "operation": operation,
            "assets": assets,
            "result": None,
        }
        prepared = recipe.get("prepared")
        roles = set(refs) | ({"prepared"} if prepared else set())
        if not isinstance(paths, dict) or paths.keys() - roles:
            raise ValueError("Use explicit locations keyed by recipe asset role.")
        base = Path(base_dir)
        job = None
        if prepared:
            directory = Path(paths.get("prepared", base / prepared["file"]))
            status, job = _verify_asset(
                "prepared",
                directory,
                prepared,
                lambda: self._prepared_job(directory, prepared, refs["run"]),
            )
            assets.append(status)
        sources = {}
        try:
            with ExitStack() as stack:
                readers = {}
                for role, ref in refs.items():
                    default = (
                        directory if prepared else base / ref.get("directory", "")
                    ) / ref["file"]
                    path = Path(paths.get(role, default))
                    if retain_sources and operation in {"compare", "rank"}:
                        path = path.resolve()
                        sources[role] = {"path": path, "run": ref}
                    status, reader = _verify_asset(
                        role,
                        path,
                        ref,
                        lambda: stack.enter_context(
                            self._receive_run(path, ref, max_run_bytes)
                        ),
                    )
                    assets.append(status)
                    if reader is not None:
                        readers[role] = reader
                if len(readers) != len(refs) or (prepared and job is None):
                    return report
                result = self._read(operation, options, readers, job)
                if prepared:
                    try:
                        self._require_pose(result, options["pose"])
                        if result["snapshot"] != prepared["snapshot"]:
                            raise ValueError(
                                "The selected input snapshot differs from the recipe."
                            )
                    except ValueError as error:
                        assets.append(
                            {
                                "role": "snapshot",
                                "status": "unavailable",
                                "detail": str(error),
                            }
                        )
                        return report
        except (_AssetChanged, FileNotFoundError) as error:
            assets.append({"role": "run", "status": "changed", "detail": str(error)})
            return report
        if sources:
            report["saved_sources"] = sources
        return {**report, "status": "replayed", "result": result}

    def _capture_replayed_work(self, source, work_key, max_run_bytes):
        path, ref = source["path"], source["run"]
        with self._receive_run(path, ref, max_run_bytes) as reader:
            job, diagnostic = None, None
            if "directory" in ref:
                try:
                    prepared = screening.LocalPreparedScreeningRun(path.parent)
                    prepared._check_result_binding(reader.configuration)
                    job = prepared
                except (OSError, ValueError) as error:
                    diagnostic = (
                        f"The prepared run folder could not be verified. {error}"
                    )
            result = self._workspace.screening._inspect_poses(
                reader, job, work_key, unavailable_prepared=diagnostic
            )
        ref = dict(ref)
        if _is_file_name(path.name):
            ref["file"] = path.name
        if job is None:
            ref.pop("directory", None)
        elif _is_file_name(job.directory.name):
            ref["directory"] = job.directory.name
        recipe = self._pose_recipe(
            ref, {"work_key": work_key, "pose": None}, job, result, scalar_fallback=True
        )
        return recipe, result

    @staticmethod
    @contextmanager
    def _receive_run(path, ref, max_run_bytes):
        with _exact_run(
            path,
            ref,
            max_run_bytes,
            allow_legacy=ref["native_format"] == _LEGACY,
            manifest_kind="recipe",
        ) as (reader, _):
            config = reader.configuration
            if (
                config["format"] != ref["native_format"]
                or config["query_sha256"] != ref["query_sha256"]
            ):
                raise _AssetChanged(
                    "The native run format or query identity differs from the recipe."
                )
            yield reader

    @staticmethod
    def _prepared_job(directory, prepared, ref):
        job = screening.LocalPreparedScreeningRun(directory)
        if job.request_hash != prepared["request_sha256"] or job.id != ref["run_id"]:
            raise _AssetChanged(
                "The prepared request identity differs from the recipe."
            )
        return job

    @staticmethod
    def _require_pose(result, pose):
        selected = pose or "original"
        if result[selected] is None or result["snapshot"] is None:
            errors = result["pose_errors"]
            raise ValueError(
                errors.get(selected)
                or errors.get("original")
                or f"The saved item has no {selected} pose."
            )

    def _read(self, operation, options, readers, job=None):
        screen = self._workspace.screening
        if operation == "compare":
            return validation.compare_screening_runs(
                options["cohort"],
                dict(options["baseline"], run_view=readers["baseline"]),
                dict(options["comparison"], run_view=readers["comparison"]),
                ef_fractions=options["ef_fractions"],
                bedroc_alpha=options["bedroc_alpha"],
            )
        reader = readers["run"]
        if operation == "page":
            return screen._page_work(reader, **options)
        if operation == "rank":
            return reader.top_results(**options)
        if operation == "inspect":
            return reader.work_item(options["work_key"])
        return {
            **screen._inspect_poses(reader, job, options["work_key"]),
            "selected_pose": options["pose"],
        }
