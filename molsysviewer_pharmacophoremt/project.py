"""Reopen exact native PharmacophoreMT assets in an existing view."""

import json
import os
from contextlib import ExitStack, contextmanager
from copy import deepcopy
from hashlib import file_digest, sha256
from pathlib import Path
from stat import S_ISREG
from tempfile import NamedTemporaryFile, TemporaryDirectory
from zipfile import BadZipFile, ZipFile

import molsysviewer as msv
from argdigest import DigestConfig, FunctionContract, arg_digest

from pharmacophoremt import io
from pharmacophoremt_results import ScreeningRunError, ScreeningRunView

from .render import _native_model_digest, _overlay_receipt, _receive_overlay

_FORMAT = "pharmacophoremt.viewer-project@1"
_SESSION_FORMAT = "pharmacophoremt.viewer-project@2"
_OVERLAY_FORMAT = "pharmacophoremt.viewer-project@3"
_MANIFEST_LIMIT = 256 * 1024
_CONFIG = DigestConfig(
    argument_digestion=False,
    standardizer=None,
    function_source=__name__,
    contract_owner="definition",
)
CONTRACTS = [
    FunctionContract(caller=f"{__name__}.Project.{name}", admits="signature")
    for name in ("save", "open", "open_session", "last_report")
]


class _AssetChanged(ValueError):
    pass


def _version(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


@contextmanager
def _asset(path, max_bytes):
    info = path.stat()
    if not S_ISREG(info.st_mode):
        raise ValueError("Choose a regular file.")
    if max_bytes is not None and info.st_size > max_bytes:
        raise ValueError(f"This asset exceeds the {max_bytes:,}-byte limit.")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        if _version(opened) != _version(info):
            raise _AssetChanged("The file changed while opening it.")
        yield stream, info.st_size
        if _version(os.fstat(stream.fileno())) != _version(info) or _version(
            path.stat()
        ) != _version(info):
            raise _AssetChanged("The file changed during verification.")


def _match_identity(actual, expected, *, manifest_kind="project"):
    if expected is not None and actual != {
        key: expected[key] for key in ("bytes", "sha256")
    }:
        raise _AssetChanged(
            f"The byte size or SHA-256 differs from the {manifest_kind}."
        )


def _binary_identity(stream, size, expected=None, *, manifest_kind="project"):
    identity = {"bytes": size, "sha256": file_digest(stream, "sha256").hexdigest()}
    _match_identity(identity, expected, manifest_kind=manifest_kind)
    return identity


def _query_asset(path, expected=None, max_bytes=None):
    with _asset(path, max_bytes) as (stream, size):
        if expected is not None and size != expected["bytes"]:
            raise _AssetChanged("The byte size differs from the project.")
        raw = stream.read() if max_bytes is None else stream.read(max_bytes + 1)
        if len(raw) != size:
            raise _AssetChanged("The query changed during verification.")
        identity = {"bytes": size, "sha256": sha256(raw).hexdigest()}
        _match_identity(identity, expected)
        text = raw.decode("utf-8")
        io.from_json(text)
    return text, identity


@contextmanager
def _exact_run(
    path, expected=None, max_bytes=None, *, allow_legacy=False, manifest_kind="project"
):
    with _asset(path, max_bytes) as (stream, size):
        if expected is not None and size != expected["bytes"]:
            raise _AssetChanged(f"The byte size differs from the {manifest_kind}.")
        identity = _binary_identity(stream, size, expected, manifest_kind=manifest_kind)
        with ScreeningRunView.open(path, allow_legacy=allow_legacy) as reader:
            if (
                expected is not None
                and reader.configuration["run_id"] != expected["run_id"]
            ):
                raise _AssetChanged(
                    f"The native run identifier differs from the {manifest_kind}."
                )
            yield reader, identity


def _session_archive(stream, max_bytes):
    try:
        with ZipFile(stream) as archive:
            if (
                max_bytes is not None
                and sum(entry.file_size for entry in archive.infolist()) > max_bytes
            ):
                raise ValueError(f"The expanded session exceeds {max_bytes:,} bytes.")
    except BadZipFile as error:
        raise ValueError("Choose a readable MolSysViewer session archive.") from error


@contextmanager
def _session_copy(path, expected, max_bytes):
    with _verified_copy(path, expected, max_bytes, "scene.msv") as target:
        _session_archive(target, max_bytes)
        yield target


@contextmanager
def _verified_copy(path, expected, max_bytes, name, *, manifest_kind="project"):
    with TemporaryDirectory(prefix="phmt-asset-") as directory:
        target = Path(directory) / name
        with _asset(path, max_bytes) as (stream, size):
            if size != expected["bytes"]:
                raise _AssetChanged(f"The byte size differs from the {manifest_kind}.")
            digest = sha256()
            copied = 0
            with target.open("wb") as output:
                while block := stream.read(1024 * 1024):
                    copied += len(block)
                    if copied > size:
                        raise _AssetChanged("The file grew during verification.")
                    digest.update(block)
                    output.write(block)
            _match_identity(
                {"bytes": copied, "sha256": digest.hexdigest()},
                expected,
                manifest_kind=manifest_kind,
            )
        yield target


def _is_digest(digest):
    return (
        isinstance(digest, str)
        and len(digest) == 64
        and all(char in "0123456789abcdef" for char in digest)
    )


def _is_file_name(name):
    return (
        isinstance(name, str)
        and name not in ("", ".", "..")
        and not any(char in name for char in ("/", "\\", ":", "\x00"))
    )


def _admit_reference(role, item, *, bound_overlay=False):
    expected = {"file", "bytes", "sha256"}
    if role == "run":
        expected.add("run_id")
    if role == "session":
        expected.add("has_query_overlay")
        if bound_overlay:
            expected.add("overlay")
    if not isinstance(item, dict) or set(item) != expected:
        raise ValueError(f"Invalid project {role} reference.")
    name, size, digest = item["file"], item["bytes"], item["sha256"]
    if (
        not _is_file_name(name)
        or type(size) is not int
        or size <= 0
        or not _is_digest(digest)
    ):
        raise ValueError(f"Invalid project {role} file identity.")
    if role == "run" and (
        not isinstance(item["run_id"], str) or not item["run_id"].strip()
    ):
        raise ValueError("Invalid native run identifier.")
    if role == "session" and not isinstance(item["has_query_overlay"], bool):
        raise ValueError("The session overlay flag must be True or False.")


def _admit_overlay(receipt, query):
    if (
        not isinstance(receipt, dict)
        or set(receipt) != {"name", "query_sha256", "shapes"}
        or receipt["query_sha256"] != query["sha256"]
        or not isinstance(receipt["name"], str)
        or not receipt["name"].strip()
        or not isinstance(receipt["shapes"], list)
        or not receipt["shapes"]
    ):
        raise ValueError("Invalid archived query overlay.")
    tags = set()
    projections = set()
    for row in receipt["shapes"]:
        if not isinstance(row, dict) or set(row) != {
            "tag",
            "site_index",
            "profile",
            "sha256",
        }:
            raise ValueError("Invalid archived query shape.")
        tag, site, profile = row["tag"], row["site_index"], row["profile"]
        if (
            not isinstance(tag, str)
            or not tag.strip()
            or type(site) is not int
            or site < 0
            or not isinstance(profile, str)
            or not profile
            or not _is_digest(row["sha256"])
            or tag in tags
            or (site, profile) in projections
        ):
            raise ValueError("Invalid or duplicate archived query shape.")
        tags.add(tag)
        projections.add((site, profile))


def _read_manifest(path):
    with _asset(path, _MANIFEST_LIMIT) as (stream, _):
        manifest = json.loads(stream.read(_MANIFEST_LIMIT + 1))
    roles = ("query", "run")
    format_name = manifest.get("format") if isinstance(manifest, dict) else None
    if format_name in (_SESSION_FORMAT, _OVERLAY_FORMAT):
        roles += ("session",)
    elif format_name != _FORMAT:
        raise ValueError("Choose a supported PharmacophoreMT project manifest.")
    if set(manifest) != {"format", *roles}:
        raise ValueError("The project manifest does not match its declared format.")
    for role in roles:
        _admit_reference(
            role, manifest[role], bound_overlay=format_name == _OVERLAY_FORMAT
        )
    if format_name == _OVERLAY_FORMAT:
        if not manifest["session"]["has_query_overlay"]:
            raise ValueError("The linked session must contain the bound query overlay.")
        _admit_overlay(manifest["session"]["overlay"], manifest["query"])
    return manifest


def _publish_manifest(path, manifest):
    text = json.dumps(manifest, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if len(text.encode("utf-8")) > _MANIFEST_LIMIT:
        raise ValueError("The project manifest exceeds 256 KiB.")
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, prefix=".phmt-project-"
    ) as staged:
        staged.write(text)
        staged.flush()
        os.link(staged.name, path)


def _verify_asset(role, location, expected, receive):
    try:
        value = receive()
    except FileNotFoundError:
        status, detail = "missing", "Choose the original file or an exact copy."
    except _AssetChanged as error:
        status, detail = "changed", str(error)
    except (OSError, ValueError, ScreeningRunError) as error:
        status, detail = "unavailable", str(error)
    else:
        return {"role": role, "file": expected["file"], "status": "verified"}, value
    return {
        "role": role,
        "file": expected["file"],
        "status": status,
        "detail": detail,
        "location": str(location),
    }, None


class Project:
    """Save and reopen a native query with its exact closed screening result."""

    def __init__(self, workspace):
        self._workspace = workspace
        self._last_report = None

    @arg_digest(config=_CONFIG)
    def save(
        self,
        path,
        *,
        query_path,
        run_path,
        session_path=None,
        session_has_overlay=False,
        session_overlay_id=None,
        max_query_bytes=None,
        max_run_bytes=None,
        max_session_bytes=None,
        skip_digestion=False,
    ):
        """Write a manifest for a saved native query and its closed run.

        Paths are on the Python host. Place the files beside the manifest, or
        supply their new locations when reopening. Saving never replaces a file.
        A linked session records the exact archive bytes and whether the
        archived scene already displays the query. Optional byte limits bound
        interactive reads, including the archive's declared expanded size.
        To manage archived shapes after reopening, pass the ID of the query's
        registered overlay as `session_overlay_id`.
        """
        work = self._workspace
        view = work._view()
        self._validate_limits(max_query_bytes, max_run_bytes, max_session_bytes)
        if not isinstance(session_has_overlay, bool):
            raise TypeError("The session overlay flag must be True or False.")
        if (
            session_has_overlay or session_overlay_id is not None
        ) and session_path is None:
            raise ValueError("Supply the session that contains the query graphics.")
        query_path, run_path = Path(query_path), Path(run_path)
        query_text, query = _query_asset(query_path, max_bytes=max_query_bytes)
        with _exact_run(run_path, max_bytes=max_run_bytes) as (reader, run):
            configuration = reader.configuration
            if configuration["query_sha256"] != query["sha256"]:
                raise ValueError("The saved run used a different native query file.")
        manifest = {
            "format": _FORMAT,
            "query": {"file": query_path.name, **query},
            "run": {"file": run_path.name, "run_id": configuration["run_id"], **run},
        }
        if session_path is not None:
            session_path = Path(session_path)
            with _asset(session_path, max_session_bytes) as (stream, size):
                session = _binary_identity(stream, size)
                _session_archive(stream, max_session_bytes)
            manifest["format"] = _SESSION_FORMAT
            manifest["session"] = {
                "file": session_path.name,
                "has_query_overlay": session_has_overlay,
                **session,
            }
            if session_overlay_id is not None:
                if (
                    not isinstance(session_overlay_id, str)
                    or session_overlay_id not in work._overlays
                    or session_overlay_id not in work._models
                ):
                    raise ValueError(
                        "Choose the displayed overlay of a registered query model."
                    )
                model = work._models[session_overlay_id]
                if _native_model_digest(model) != _native_model_digest(
                    io.from_json(query_text)
                ):
                    raise ValueError(
                        "The selected overlay belongs to a different query revision."
                    )
                receipt = _overlay_receipt(
                    view, work._overlays[session_overlay_id], query["sha256"]
                )
                with _session_copy(session_path, session, max_session_bytes) as exact:
                    with msv.load_session(exact) as archived:
                        _receive_overlay(archived, model, receipt)
                _admit_overlay(receipt, query)
                manifest["format"] = _OVERLAY_FORMAT
                manifest["session"].update(has_query_overlay=True, overlay=receipt)
        for role in manifest.keys() - {"format"}:
            _admit_reference(
                role,
                manifest[role],
                bound_overlay=manifest["format"] == _OVERLAY_FORMAT,
            )
        _publish_manifest(Path(path), manifest)
        return manifest

    @arg_digest(config=_CONFIG)
    def open(
        self,
        path,
        *,
        query_path=None,
        run_path=None,
        show=True,
        max_query_bytes=None,
        max_run_bytes=None,
        skip_digestion=False,
    ):
        """Open a v1 manifest with optional explicit file locations.

        By default, look for both files beside the manifest. Attach anything
        only after both files verify. Returns detached results or unresolved
        references that can be retried with exact copies at new locations.
        Use `show=False` if the scene already includes the query graphics.
        """
        _, report = self._restore(
            path,
            query_path=query_path,
            run_path=run_path,
            show=show,
            max_query_bytes=max_query_bytes,
            max_run_bytes=max_run_bytes,
        )
        return report

    @arg_digest(config=_CONFIG)
    def open_session(
        self,
        path,
        *,
        query_path=None,
        run_path=None,
        session_path=None,
        max_query_bytes=None,
        max_run_bytes=None,
        max_session_bytes=None,
        skip_digestion=False,
    ):
        """Return a new Viewer and report for a project with a linked session.

        The files must match before the session opens. Missing or changed
        files return `(None, report)`. The caller owns the returned view.
        """

        def receive(source, attach):
            restored = msv.load_session(source)
            try:
                attach(restored)
            except BaseException:
                restored.close()
                raise
            return restored

        return self._restore(
            path,
            query_path=query_path,
            run_path=run_path,
            session_path=session_path,
            max_query_bytes=max_query_bytes,
            max_run_bytes=max_run_bytes,
            max_session_bytes=max_session_bytes,
            receive_session=receive,
            require_session=True,
        )

    def _open_panel(self, path, **options):
        def receive(source, attach):
            host = self._workspace._view().addons.manager.presentations
            if not host.destinations:
                raise RuntimeError("Open the linked session from Python on this host.")

            def initialize(view):
                msv.load_session(source, view=view)
                attach(view)

            return host.prepare(initialize, title="PharmacophoreMT project")

        return self._restore(path, receive_session=receive, **options)

    def _restore(
        self,
        path,
        *,
        query_path=None,
        run_path=None,
        session_path=None,
        show=True,
        max_query_bytes=None,
        max_run_bytes=None,
        max_session_bytes=None,
        receive_session=None,
        require_session=False,
    ):
        work = self._workspace
        work._view()
        if not isinstance(show, bool):
            raise TypeError("Show must be True or False.")
        self._validate_limits(max_query_bytes, max_run_bytes, max_session_bytes)
        path = Path(path).resolve()
        manifest = _read_manifest(path)
        query = manifest["query"]
        run = manifest["run"]
        session = manifest.get("session")
        if session is not None and receive_session is None:
            raise ValueError("Use project.open_session() for a linked Viewer session.")
        if session is None and (require_session or session_path is not None):
            raise ValueError("This project has no linked Viewer session.")
        query_path = (
            path.parent / query["file"] if query_path is None else Path(query_path)
        )
        run_path = path.parent / run["file"] if run_path is None else Path(run_path)

        def receive_run():
            with _exact_run(run_path, run, max_run_bytes) as (reader, _):
                configuration = reader.configuration
                if configuration["query_sha256"] != query["sha256"]:
                    raise _AssetChanged(
                        "The saved run used a different native query file."
                    )
                return work.screening._saved_progress(reader), configuration

        query_status, query_data = _verify_asset(
            "query",
            query_path,
            query,
            lambda: _query_asset(query_path, query, max_query_bytes),
        )
        run_status, run_data = _verify_asset("run", run_path, run, receive_run)
        report = {
            "status": "unresolved",
            "manifest": manifest,
            "assets": [query_status, run_status],
        }
        restored = None
        destination = None
        attachment = None
        with ExitStack() as sources:
            source = None
            if session is not None:
                session_path = (
                    path.parent / session["file"]
                    if session_path is None
                    else Path(session_path)
                )
                status, source = _verify_asset(
                    "session",
                    session_path,
                    session,
                    lambda: sources.enter_context(
                        _session_copy(session_path, session, max_session_bytes)
                    ),
                )
                report["assets"].append(status)
            if query_data is not None and run_data is not None:
                text, _ = query_data
                snapshot, configuration = run_data

                def attach(view):
                    nonlocal destination, attachment
                    destination = view.addons.pharmacophoremt
                    draw = show if session is None else not session["has_query_overlay"]
                    model_id = destination.models.import_json(text, show=draw)
                    saved = destination.screening._remember_saved(
                        run_path, run["file"], snapshot, configuration, exact_run=run
                    )
                    attachment = {
                        "model_id": model_id,
                        "attachment_id": saved["attachment_id"],
                    }
                    if session is not None and "overlay" in session:
                        destination._overlays[model_id] = _receive_overlay(
                            view, destination._model(model_id), session["overlay"]
                        )
                        attachment["overlay_id"] = model_id

                if session is None:
                    attach(work._view())
                elif source is not None:
                    status, restored = _verify_asset(
                        "session",
                        session_path,
                        session,
                        lambda: receive_session(source, attach),
                    )
                    report["assets"][-1] = status
        if attachment is not None and (session is None or restored is not None):
            report.update(status="restored", **attachment)
            if destination is not work:
                destination.project._record(report)
        self._record(report)
        return restored, self.last_report()

    def _record(self, report):
        self._last_report = report
        self._workspace._notify()

    @arg_digest(config=_CONFIG)
    def last_report(self, *, skip_digestion=False):
        """Return the latest detached restore report for this view, if any."""
        self._workspace._view()
        return deepcopy(self._last_report)

    @staticmethod
    def _validate_limits(*limits):
        if any(
            limit is not None and (type(limit) is not int or limit <= 0)
            for limit in limits
        ):
            raise ValueError("An asset byte limit must be a positive integer.")
