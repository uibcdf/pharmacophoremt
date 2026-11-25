"""Reopen exact native PharmacophoreMT assets in an existing view."""

import json
import os
from contextlib import contextmanager
from copy import deepcopy
from hashlib import file_digest, sha256
from pathlib import Path
from stat import S_ISREG
from tempfile import NamedTemporaryFile

from argdigest import DigestConfig, FunctionContract, arg_digest

from pharmacophoremt import io
from pharmacophoremt_results import ScreeningRunError, ScreeningRunView

_FORMAT = "pharmacophoremt.viewer-project@1"
_MANIFEST_LIMIT = 16 * 1024
_CONFIG = DigestConfig(
    argument_digestion=False,
    standardizer=None,
    function_source=__name__,
    contract_owner="definition",
)
CONTRACTS = [
    FunctionContract(caller=f"{__name__}.Project.{name}", admits="signature")
    for name in ("save", "open", "last_report")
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


def _match_identity(actual, expected):
    if expected is not None and actual != {
        key: expected[key] for key in ("bytes", "sha256")
    }:
        raise _AssetChanged("The byte size or SHA-256 differs from the project.")


def _run_identity(stream, size, expected=None):
    identity = {"bytes": size, "sha256": file_digest(stream, "sha256").hexdigest()}
    _match_identity(identity, expected)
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
def _exact_run(path, expected=None, max_bytes=None):
    with _asset(path, max_bytes) as (stream, size):
        if expected is not None and size != expected["bytes"]:
            raise _AssetChanged("The byte size differs from the project.")
        identity = _run_identity(stream, size, expected)
        with ScreeningRunView.open(path) as reader:
            if (
                expected is not None
                and reader.configuration["run_id"] != expected["run_id"]
            ):
                raise _AssetChanged(
                    "The native run identifier differs from the project."
                )
            yield reader, identity


def _admit_reference(role, item):
    expected = {"file", "bytes", "sha256"}
    if role == "run":
        expected.add("run_id")
    if not isinstance(item, dict) or set(item) != expected:
        raise ValueError(f"Invalid project {role} reference.")
    name, size, digest = item["file"], item["bytes"], item["sha256"]
    if (
        not isinstance(name, str)
        or name in ("", ".", "..")
        or any(char in name for char in ("/", "\\", ":", "\x00"))
        or type(size) is not int
        or size <= 0
        or not isinstance(digest, str)
        or len(digest) != 64
        or any(char not in "0123456789abcdef" for char in digest)
    ):
        raise ValueError(f"Invalid project {role} file identity.")
    if role == "run" and (
        not isinstance(item["run_id"], str) or not item["run_id"].strip()
    ):
        raise ValueError("Invalid native run identifier.")


def _read_manifest(path):
    with _asset(path, _MANIFEST_LIMIT) as (stream, _):
        manifest = json.loads(stream.read(_MANIFEST_LIMIT + 1))
    if (
        not isinstance(manifest, dict)
        or set(manifest) != {"format", "query", "run"}
        or manifest["format"] != _FORMAT
    ):
        raise ValueError(f"Choose a {_FORMAT} manifest.")
    for role in ("query", "run"):
        _admit_reference(role, manifest[role])
    return manifest


def _publish_manifest(path, manifest):
    text = json.dumps(manifest, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if len(text.encode("utf-8")) > _MANIFEST_LIMIT:
        raise ValueError("The project manifest exceeds 16 KiB.")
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
        max_query_bytes=None,
        max_run_bytes=None,
        skip_digestion=False,
    ):
        """Write a v1 manifest for a saved native query and its closed run.

        Paths are on the Python host. Place the files beside the manifest, or
        supply their new locations when reopening. Saving never replaces a file.
        Optional byte limits bound the reads in interactive hosts.
        """
        self._workspace._view()
        self._validate_limits(max_query_bytes, max_run_bytes)
        query_path, run_path = Path(query_path), Path(run_path)
        _, query = _query_asset(query_path, max_bytes=max_query_bytes)
        with _exact_run(run_path, max_bytes=max_run_bytes) as (reader, run):
            configuration = reader.configuration
            if configuration["query_sha256"] != query["sha256"]:
                raise ValueError("The saved run used a different native query file.")
        manifest = {
            "format": _FORMAT,
            "query": {"file": query_path.name, **query},
            "run": {"file": run_path.name, "run_id": configuration["run_id"], **run},
        }
        for role in ("query", "run"):
            _admit_reference(role, manifest[role])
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
        work = self._workspace
        work._view()
        if not isinstance(show, bool):
            raise TypeError("Show must be True or False.")
        self._validate_limits(max_query_bytes, max_run_bytes)
        path = Path(path).resolve()
        manifest = _read_manifest(path)
        query = manifest["query"]
        run = manifest["run"]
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
        if query_data is not None and run_data is not None:
            text, _ = query_data
            snapshot, configuration = run_data
            model_id = work.models.import_json(text, show=show)
            saved = work.screening._remember_saved(
                run_path, run["file"], snapshot, configuration, exact_run=run
            )
            report.update(
                status="restored",
                model_id=model_id,
                attachment_id=saved["attachment_id"],
            )
        self._last_report = report
        work._notify()
        return self.last_report()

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
