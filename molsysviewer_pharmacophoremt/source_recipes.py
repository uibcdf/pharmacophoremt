"""Native molecular snapshots for replay of reviewed Viewer operations."""

import json
import os
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import molsysmt as msm

from pharmacophoremt import io

from .project import (
    _asset,
    _binary_identity,
    _is_digest,
    _is_file_name,
    _verified_copy,
    _verify_asset,
)

FORMAT = "pharmacophoremt.viewer-source-recipe@1"
_COMMON = {"structure_index", "chemical_state"}
_SCREENS = {"evaluate", "evaluate_poses", "score_frames"}
_METHOD_OPTIONS = {
    "from_ligand": (set(), {"features", "radius", "name"}),
    "from_ligands": ({"method", "options"}, set()),
    "from_complex": ({"interaction_names"}, {"radius", "name"}),
    "from_receptor": (
        {"donor_distances", "aromatic_distances", "radius", "max_hypotheses"},
        {"name"},
    ),
    "evaluate": (set(), set()),
    "evaluate_poses": ({"method", "evaluator_options"}, {"evaluation_options"}),
    "score_frames": ({"score_method"}, set()),
}
CONSENSUS_LIMITS = {
    "aligned": {"max_matrix_entries": 100_000},
    "aligned_cliques": {
        "max_graph_nodes": 64,
        "max_cliques": 200,
        "max_combinations": 200,
    },
    "rigid": {
        "max_graph_nodes": 64,
        "max_cliques": 200,
        "max_trials": 1000,
        "max_fits": 50,
        "max_layouts": 50,
        "max_combinations": 200,
        "max_matrix_entries": 100_000,
    },
}
PANEL_SOURCE_BYTES = 32 * 1024**2
_PANEL_ATOMS = 4096
_PANEL_FRAMES = 32
_PANEL_QUERY_SITES = 128


def _integer(value, lower, upper=None):
    return type(value) is int and lower <= value and (upper is None or value <= upper)


def _indices(values):
    return (
        isinstance(values, list)
        and bool(values)
        and all(_integer(value, 0) for value in values)
        and len(values) == len(set(values))
    )


def _settings(operation, options):
    if (
        not isinstance(operation, str)
        or operation not in _METHOD_OPTIONS
        or not isinstance(options, dict)
    ):
        raise ValueError("Choose a supported source recipe operation and options.")
    options = json.loads(json.dumps(options, allow_nan=False))
    required, optional = _METHOD_OPTIONS[operation]
    selector = "selections" if operation == "from_ligands" else "selection"
    required = required | _COMMON | {selector}
    if not required <= options.keys() <= required | optional:
        raise ValueError("Supply the native options of the reviewed source operation.")
    state = options["chemical_state"]
    if not _integer(options["structure_index"], 0) or (
        state not in ("reference", "structure") and not _integer(state, 0)
    ):
        raise ValueError("Supply the original structure index and chemical state.")
    if selector == "selection":
        if not _indices(options[selector]):
            raise ValueError("Supply the resolved source atom indices.")
    elif (
        not isinstance(options[selector], list)
        or not 2 <= len(options[selector]) <= 8
        or not all(_indices(atoms) for atoms in options[selector])
    ):
        raise ValueError(
            "Supply separate resolved selections for two to eight ligands."
        )
    if operation == "from_receptor" and not _integer(options["max_hypotheses"], 0, 50):
        raise ValueError("Use up to 50 receptor hypotheses in a source recipe.")
    if operation == "from_ligands":
        _consensus_settings(options)
    elif operation == "evaluate_poses":
        _fit_settings(options)
    elif (
        operation == "score_frames"
        and options["score_method"] != "checked_pose_coverage@1"
    ):
        raise ValueError("Choose checked_pose_coverage@1 for a structure score recipe.")
    return options


def _consensus_settings(options):
    method, supplied = options["method"], options["options"]
    limits = CONSENSUS_LIMITS.get(method) if isinstance(method, str) else None
    if (
        limits is None
        or not isinstance(supplied, dict)
        or set(supplied) != {*limits, "min_support", "distance_tolerance"}
        or not all(
            _integer(supplied[key], 1, maximum) for key, maximum in limits.items()
        )
        or not _integer(supplied["min_support"], 2, len(options["selections"]))
    ):
        raise ValueError(
            "Use the reviewed consensus settings and limits for this method."
        )


def _fit_settings(options):
    method, settings = options["method"], options["evaluator_options"]
    if (
        method not in ("rigid", "conformers")
        or not isinstance(settings, dict)
        or set(settings) != {"max_trials"}
        or not _integer(settings["max_trials"], 1, 10_000)
    ):
        raise ValueError("Use a reviewed rigid or conformer fit with a trial limit.")
    evaluations = options.get("evaluation_options", {})
    if method == "rigid":
        if evaluations != {}:
            raise ValueError("Use the reviewed rigid pose settings.")
        return
    if (
        not isinstance(evaluations, dict)
        or set(evaluations) != {"structure_indices", "on_error"}
        or evaluations["on_error"] != "record"
        or not _indices(evaluations["structure_indices"])
        or len(evaluations["structure_indices"]) > 8
        or len(evaluations["structure_indices"]) * settings["max_trials"] > 10_000
    ):
        raise ValueError(
            "Use up to eight structures and 10,000 total conformer trials."
        )


def _receive_document(document):
    operation = document.get("operation")
    options = _settings(operation, document.get("options"))
    screened = operation in _SCREENS
    if set(document) != (
        {"format", "operation", "source", "options"}
        | ({"query"} if screened else set())
    ):
        raise ValueError("The source recipe does not match its operation.")
    file = document["source"]
    if (
        not isinstance(file, dict)
        or set(file) != {"file", "bytes", "sha256"}
        or not _is_file_name(file["file"])
        or not file["file"].lower().endswith(".h5msm")
        or not _integer(file["bytes"], 1)
        or not _is_digest(file["sha256"])
    ):
        raise ValueError("Supply a valid H5MSM reference for this source recipe.")
    query = None
    if screened:
        record = document["query"]
        if (
            not isinstance(record, dict)
            or set(record) != {"json", "sha256"}
            or not isinstance(record["json"], str)
            or sha256(record["json"].encode("utf-8")).hexdigest() != record["sha256"]
        ):
            raise ValueError(
                "The native query differs from the recorded recipe identity."
            )
        query = io.from_json(record["json"])
    return operation, options, dict(file), query


def _run(work, operation, source, query, options, source_identity):
    if operation == "score_frames":
        settings = {
            key: value for key, value in options.items() if key != "score_method"
        }
        report = work.screening.score_frames(query, molecular_system=source, **settings)
        report["source_sha256"] = source_identity["sha256"]
        return {"trajectory": source, "query": query, "report": report}
    if operation in _SCREENS:
        return getattr(work.screening, operation)(
            query, molecular_system=source, **options
        )
    return getattr(work.modeler, operation)(molecular_system=source, **options)


def _panel_axes(atoms, frames):
    if not _integer(atoms, 1, _PANEL_ATOMS) or not _integer(frames, 1, _PANEL_FRAMES):
        raise ValueError(
            "Use Python for molecular sources above 4,096 atoms or 32 structures."
        )


def _panel_settings(operation, options, query):
    if query is not None and query.n_interaction_sites > _PANEL_QUERY_SITES:
        raise ValueError(
            "Use Python for source recipes with more than 128 query sites."
        )
    if operation == "from_receptor" and any(
        not isinstance(options[key], list) or len(options[key]) > 16
        for key in ("donor_distances", "aromatic_distances")
    ):
        raise ValueError(
            "Use lists of up to sixteen offsets per receptor feature in the panel."
        )


def capture(
    work,
    path,
    operation,
    options,
    query,
    max_bytes,
    *,
    panel=False,
    expected_source=None,
):
    path = Path(path)
    if not _is_file_name(path.name) or path.suffix.lower() != ".h5msm":
        raise ValueError("Choose a new .h5msm path for the molecular source.")
    if path.exists() or path.is_symlink():
        raise FileExistsError("Choose a new source snapshot path.")
    options = _settings(operation, options)
    recipe = {"format": FORMAT, "operation": operation, "options": options}
    if operation in _SCREENS:
        if query is None:
            raise ValueError("Supply the native query used by the evaluation or fit.")
        text = io.as_json(work._model(query))
        recipe["query"] = {
            "json": text,
            "sha256": sha256(text.encode("utf-8")).hexdigest(),
        }
        query = io.from_json(text)
    elif query is not None:
        raise ValueError("The chosen modeling operation creates its own query.")
    if panel:
        _panel_settings(operation, options, query)

    def save(system, *_):
        if expected_source is not None and work._source_key() != expected_source:
            raise ValueError("Review the current molecular source before capturing it.")
        if panel:
            _panel_axes(*msm.get(system, n_atoms=True, n_structures=True))
        if operation == "score_frames":
            work.screening._frame_scope(
                query,
                system,
                options["selection"],
                options["structure_index"],
                options["chemical_state"],
            )
        msm.h5msm.write(system, str(staged), format_version="1.0")

    with TemporaryDirectory(dir=path.parent, prefix=".phmt-source-") as directory:
        staged = Path(directory) / "source.h5msm"
        work._read(save, None, "all", None, "reference")
        with _asset(staged, max_bytes) as (stream, size):
            recipe["source"] = {"file": path.name, **_binary_identity(stream, size)}
            result = _run(
                work,
                operation,
                msm.h5msm.read(str(staged)),
                query,
                options,
                recipe["source"],
            )
        os.link(staged, path)
    return recipe, result


def replay(work, recipe, base_dir, paths, max_bytes, *, panel=False):
    operation, options, ref, query = _receive_document(recipe)
    if panel:
        _panel_settings(operation, options, query)
    if not isinstance(paths, dict) or paths.keys() - {"source"}:
        raise ValueError("Use the source role for a relocated H5MSM file.")
    path = Path(paths.get("source", Path(base_dir) / ref["file"]))

    def receive():
        with _verified_copy(
            path, ref, max_bytes, "source.h5msm", manifest_kind="recipe"
        ) as exact:
            if panel:
                sizes = msm.h5msm.read_axis_sizes(str(exact))
                _panel_axes(
                    sizes.get(("structures", None, "atom")),
                    sizes.get(("structures", None, "structure")),
                )
            return msm.h5msm.read(str(exact))

    status, source = _verify_asset("source", path, ref, receive)
    result = (
        None if source is None else _run(work, operation, source, query, options, ref)
    )
    return {
        "status": "unresolved" if source is None else "replayed",
        "operation": operation,
        "assets": [status],
        "result": result,
    }
