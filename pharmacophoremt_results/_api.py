"""Public screening-run storage and read-only evidence orchestration."""

import argparse
import json
import sqlite3
import sys
from contextlib import closing
from itertools import islice
from pathlib import Path

from argdigest import arg_digest
from smonitor import signal

from . import _exports, _store
from ._diagnostics import ScreeningRunError
from ._digestion import config


def _invoke(operation, function, *args, **kwargs):
    try:
        return function(*args, **kwargs)
    except ScreeningRunError:
        raise
    except _store._RunBindingMismatch as error:
        raise ScreeningRunError(
            operation=operation, reason=str(error), binding=error.binding
        ) from error
    except (OSError, ValueError, sqlite3.Error) as error:
        raise ScreeningRunError(operation=operation, reason=str(error)) from error


def _iterate(operation, source):
    try:
        yield from source
    except ScreeningRunError:
        raise
    except (OSError, ValueError, sqlite3.Error) as error:
        raise ScreeningRunError(operation=operation, reason=str(error)) from error
    finally:
        source.close()


@signal(tags=["results", "json", "encode"])
@arg_digest(config=config("canonical_json"))
def canonical_json(value, *, skip_digestion=False):
    """Encode finite plain JSON data without changing key types or units.

    Objects must have string keys; values are plain dict/list/string/bool/int,
    finite float or None. Cycles, duplicate keys on reading, nonfinite values
    and implicit conversion of arbitrary Python objects are refused. This codec
    does not interpret a scientific schema or authenticate its declared values.
    A literal ``skip_digestion=True`` skips argument digestion while retaining
    the codec's validation and canonical encoding.
    """
    return _invoke("encode JSON", _store.canonical_json, value)


class ScreeningRunStore:
    """An exclusively owned writer for ``pharmacophoremt.screening-run@1``.

    Construct with :meth:`create` or :meth:`open`, then close or use a context
    manager. Creation never replaces a destination. Reopening requires exact
    query, context and original ordered manifest identities. Neither operation
    loads molecular providers, validates molecular preparation or runs a query.

    Creation, reopening, attempt operations and inspection accept keyword-only
    ``skip_digestion=False``. With literal ``True``, callers supply canonical
    arguments. The writer still verifies run bindings and attempt transitions.

    Begin, stage and publish are separate retained transactions. Only publication
    confirms a terminal outcome. Confirmed failures stay unscored and immutable;
    retry or changed settings require a new run, optionally linked by parent ID.
    Interruptions can cause recomputation before confirmation or prevent external
    delivery after confirmation. Read ``results()`` for the authoritative view.

    Checksums and supplied compatibility metadata establish consistency, not
    authentication, biological independence or complete provider qualification.
    The single-owner local SQLite contract makes no power-loss, network-filesystem
    or multiwriter guarantee. Close this writer before opening a read-only view.
    """

    def __init__(self, ledger):
        if not isinstance(ledger, _store.ScreeningLedger):
            raise ScreeningRunError(
                operation="construct a writer",
                reason="use ScreeningRunStore.create or ScreeningRunStore.open",
            )
        self._ledger = ledger

    @classmethod
    @signal(tags=["results", "run", "create"])
    @arg_digest(config=config("ScreeningRunStore.create"))
    def create(
        cls,
        path,
        *,
        run_id,
        query_bytes,
        context,
        manifest_path,
        parent_run_id=None,
        skip_digestion=False,
    ):
        """Create a fresh run from exact query bytes and a three-key JSONL manifest.

        ``context`` is detached finite JSON. Each manifest record has exactly
        ``work_key``, ``source_key`` and ``occurrence_key``. Work keys are unique;
        repeated source/occurrence keys preserve original multiplicity. No
        molecular/chemical equivalence or independent-assay count is inferred.
        A failed creation retains its new file for inspection; never reuse that
        file as a valid run without successful opening and verification.
        """
        ledger = _invoke(
            "create a run",
            _store.ScreeningLedger.create,
            path,
            run_id=run_id,
            query_bytes=query_bytes,
            context=context,
            manifest_path=manifest_path,
            parent_run_id=parent_run_id,
        )
        return cls(ledger)

    @classmethod
    @signal(tags=["results", "run", "reopen"])
    @arg_digest(config=config("ScreeningRunStore.open"))
    def open(cls, path, *, query_bytes, context, manifest_path, skip_digestion=False):
        """Reopen the same public-format run, checking bindings before mutation.

        An incompatible saved binding raises ``ScreeningRunError`` with
        ``extra["binding"]`` set to ``"query"``, ``"context"``, or ``"manifest"``
        for the first mismatch in that order.

        Legacy experimental files cannot be resumed through this writer. Their
        explicit read-only admission in :class:`ScreeningRunView` is a separate
        operation and performs no migration or rewriting.
        """
        ledger = _invoke(
            "reopen a run",
            _store.ScreeningLedger.open,
            path,
            query_bytes=query_bytes,
            context=context,
            manifest_path=manifest_path,
        )
        return cls(ledger)

    @property
    def run_id(self):
        return self._ledger.run_id

    @property
    def parent_run_id(self):
        return self._ledger.parent_run_id

    @property
    def query_bytes(self):
        """Original immutable saved bytes, including any original geometry."""
        return self._ledger.query_bytes

    @property
    def context(self):
        """Detach the original execution and producer declarations."""
        return _invoke("read run context", lambda: self._ledger.context)

    @property
    def configuration(self):
        """Detach complete saved configuration while this connection is open."""
        return _invoke(
            "read run configuration",
            lambda: _store.ReferenceRunView(self._ledger).configuration,
        )

    @arg_digest(config=config("ScreeningRunStore.expected"))
    def expected(self, ordinal, *, skip_digestion=False):
        """Return one ordered three-key mapping, or None after declared work."""
        return _invoke("read declared work", self._ledger.expected, ordinal)

    @arg_digest(config=config("ScreeningRunStore.begin"))
    def begin(self, work_key, *, skip_digestion=False):
        """Retain a new unpublished attempt for a known unconfirmed work key."""
        return _invoke("begin an attempt", self._ledger.begin, work_key)

    @arg_digest(config=config("ScreeningRunStore.stage"))
    def stage(self, attempt_id, outcome, *, skip_digestion=False):
        """Stage detached canonical evidence without confirming its visibility."""
        return _invoke("stage an outcome", self._ledger.stage, attempt_id, outcome)

    @signal(tags=["results", "run", "confirm"])
    @arg_digest(config=config("ScreeningRunStore.publish"))
    def publish(self, attempt_id, *, skip_digestion=False):
        """Confirm one outcome atomically; identical republication returns False."""
        return _invoke("confirm an outcome", self._ledger.publish, attempt_id)

    @arg_digest(config=config("ScreeningRunStore.committed"))
    def committed(self, work_key, *, skip_digestion=False):
        """Detach a confirmed outcome, or None while that work is pending."""
        return _invoke("read a confirmed outcome", self._ledger.committed, work_key)

    @arg_digest(config=config("ScreeningRunStore.results"))
    def results(self, *, skip_digestion=False):
        """Iterate all confirmed original outcomes in declared manifest order."""
        return _iterate("read saved outcomes", self._ledger.results())

    @arg_digest(config=config("ScreeningRunStore.attempts"))
    def attempts(self, work_key, *, skip_digestion=False):
        """Iterate retained attempt states for one known work key."""
        return _iterate("read retained attempts", self._ledger.attempts(work_key))

    @signal(tags=["results", "run", "progress"])
    @arg_digest(config=config("ScreeningRunStore.progress"))
    def progress(self, *, skip_digestion=False):
        """Count confirmed/pending work and attempts between writes, without ranking.

        Use this owned writer connection; a separate read view requires closing
        the writer first. Semantics match :meth:`ScreeningRunView.progress`.
        """
        return _invoke(
            "inspect saved progress", _store.ReferenceRunView(self._ledger).progress
        )

    @signal(tags=["results", "run", "summary"])
    @arg_digest(config=config("ScreeningRunStore.summary"))
    def summary(self, *, score_method, skip_digestion=False):
        """Inspect work coverage between writes using the caller-owned connection."""
        return _invoke(
            "summarize saved work",
            _store.ReferenceRunView(self._ledger).summary,
            score_method=score_method,
        )

    @signal(tags=["results", "run", "rank"])
    @arg_digest(config=config("ScreeningRunStore.top_results"))
    def top_results(self, *, score_method, limit, skip_digestion=False):
        """Inspect observed ranks between writes, retaining at most limit payloads."""
        return _invoke(
            "rank observed work",
            _store.ReferenceRunView(self._ledger).top_results,
            score_method=score_method,
            limit=limit,
        )

    def close(self):
        """Release this connection; existing saved evidence remains unchanged."""
        return _invoke("close a run", self._ledger.close)

    def __enter__(self):
        _invoke("enter a run", self._ledger.__enter__)
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()


class ScreeningRunView:
    """A verified read-only snapshot of saved screening evidence.

    Opening verifies configuration, query bytes, every mapping and every attempt,
    including unpublished records and work outside a requested ranking. Close
    any exclusive writer before opening, and close this view before resuming.
    The view remains fixed until closure and never executes stored code, loads
    molecular/citation providers, recomputes scores or creates attribution.

    Opening, inspection and export accept keyword-only ``skip_digestion=False``.
    With literal ``True``, callers supply canonical arguments. Saved-file
    verification, result checks and exclusive export publication still apply.

    Counts describe declared work, not independent compounds. Top results cover
    observed scored work only; valid zero negatives remain scored and failures
    remain unscored. Selection scans outcomes and retains at most K payloads;
    opening verifies the whole file. This is neither an index nor a global
    top-K proof for incomplete work. Original full bodies can contain geometry.
    """

    def __init__(self, view):
        if not isinstance(view, _store.ScreeningRunViewCore):
            raise ScreeningRunError(
                operation="construct a view",
                reason="use ScreeningRunView.open",
            )
        self._view = view

    @classmethod
    @signal(tags=["results", "read", "open"])
    @arg_digest(config=config("ScreeningRunView.open"))
    def open(cls, path, *, allow_legacy=False, skip_digestion=False):
        """Read public v1 files, optionally admitting the old reference format.

        ``allow_legacy=True`` permits read-only inspection of
        ``pharmacophoremt.reference-ledger@1``. It leaves the original format,
        producer context and file bytes unchanged, authorizing no migration or
        resumption under the current scientific software.
        """
        view = _invoke(
            "open saved evidence",
            _store.ScreeningRunViewCore.open,
            path,
            allow_legacy=allow_legacy,
        )
        return cls(view)

    @property
    def configuration(self):
        """Detach original versions, identities and exact execution declarations."""
        return _invoke("read original configuration", lambda: self._view.configuration)

    @property
    def query_bytes(self):
        """Return exact original saved query bytes, without loading its producer."""
        return _invoke("read original query", lambda: self._view.query_bytes)

    @signal(tags=["results", "read", "manifest"])
    @arg_digest(config=config("ScreeningRunView.work_items"))
    def work_items(self, *, status=None, source_key=None, skip_digestion=False):
        """Stream detached declared work, including pending/unpublished entries.

        Each record contains manifest_ordinal, work_key, source_key and
        occurrence_key. Original order and repeated source/occurrence identities
        are preserved. These identities do not establish chemical independence.
        Keep this caller-owned view open while consuming the iterator.

        Optional status selects exact confirmed matched/not_matched/failed or
        unconfirmed pending work. Staged drafts remain pending. None retains all
        original work. Selection adds no native payload, ranking or attribution;
        a native status is not a chemical activity label or active-worker state.
        Confirmed filtering decodes outcomes lazily; pending filtering reads
        publication membership. Opening still verifies the complete saved file.

        Optional source_key selects the exact original nonempty opaque string,
        intersected with status when supplied. None leaves source unrestricted;
        an unknown key yields no records. No trimming, case folding, chemical
        grouping or compound alias inference occurs. Source selection excludes
        other sources before decoding selected confirmed outcomes.
        """
        options = {}
        if status is not None:
            options["status"] = status
        if source_key is not None:
            options["source_key"] = source_key
        source = self._view.work_items(**options)
        return _iterate("read declared work", source)

    @signal(tags=["results", "read", "sources"])
    @arg_digest(config=config("ScreeningRunView.source_items"))
    def source_items(self, *, skip_digestion=False):
        """Browse exact original source labels in first manifest encounter order.

        Yield detached source_key, first_manifest_ordinal and declared_work
        records. Count every declared work entry, including repeated occurrences
        and all confirmed/pending states. Publication does not change this
        immutable-manifest inventory. Labels are literal: no normalization,
        compound alias inference or chemical-equivalence grouping occurs. Counts
        describe declared work and labels, not independent compounds.

        Keep this caller-owned view open while consuming the iterator; partial
        consumers close it explicitly. Opening still verifies the complete saved
        file, including every original outcome. Subsequent inventory grouping
        decodes no native/draft payload and creates no scientific credit. SQLite
        grouping/sorting may scan/store the complete manifest; a prefix does not
        bound admission/SQL work or establish an index or large-library speed.
        """
        return _iterate("read declared sources", self._view.source_items())

    @signal(tags=["results", "read", "work"])
    @arg_digest(config=config("ScreeningRunView.work_item"))
    def work_item(self, work_key, *, skip_digestion=False):
        """Inspect one exact work key and its original confirmed evidence.

        Return detached original run/work identity, manifest mapping, confirmed
        flag, native status or pending, retained attempt counts and the complete
        original confirmed outcome or None. Staged/never-started work stays
        pending without disclosing unpublished payloads. Counts describe retained
        attempts, not active workers. Valid zero negatives and native failures
        retain their original distinction, scores, units and attribution.

        Keep this caller-owned view open. Unknown/invalid keys and closed/foreign
        thread connections refuse through ScreeningRunError. No score criterion,
        molecular access or new attribution is required. Opening still verifies
        the full run; attempt traversal is linear and the selected original
        native evidence can contain geometry. The caller owns its disclosure.
        """
        return _invoke("inspect declared work", self._view.work_item, work_key)

    @signal(tags=["results", "read", "progress"])
    @arg_digest(config=config("ScreeningRunView.progress"))
    def progress(self, *, skip_digestion=False):
        """Inspect saved work and attempts without choosing a ranking criterion.

        Returns detached run/parent IDs, ``counts``, ``attempts`` and
        ``manifest_work_complete``. Work counts separate declared, committed,
        scored, matched, not-matched, failed and pending items. Attempts separate
        started, staged and committed records; unpublished stages remain pending.
        No native payload, query, score criterion or ranking is returned.

        Complete declared work may include failures. Counts describe work items,
        not independent compounds or biological validity. Empty work is complete.
        Opening fully verifies saved evidence. The first call scans confirmed
        outcomes; later calls reuse detached counts within that same read-only
        snapshot. Close and reopen to inspect a later writer state. No scientific
        computation is performed.

        >>> with ScreeningRunView.open('run.sqlite3') as view:
        ...     pending = view.progress()['counts']['pending_work']
        """
        return _invoke("inspect saved progress", self._view.progress)

    @signal(tags=["results", "read", "summary"])
    @arg_digest(config=config("ScreeningRunView.summary"))
    def summary(self, *, score_method, skip_digestion=False):
        """Count confirmed/failed/pending work and retained attempts separately."""
        return _invoke(
            "summarize saved work", self._view.summary, score_method=score_method
        )

    @signal(tags=["results", "read", "rank"])
    @arg_digest(config=config("ScreeningRunView.top_results"))
    def top_results(self, *, score_method, limit, skip_digestion=False):
        """Select observed scores descending, with original manifest order for ties."""
        return _invoke(
            "rank observed work",
            self._view.top_results,
            score_method=score_method,
            limit=limit,
        )

    @arg_digest(config=config("ScreeningRunView.results"))
    def results(self, *, skip_digestion=False):
        """Iterate detached full confirmed outcomes in manifest order."""
        return _iterate("read original outcomes", self._view.results())

    @signal(tags=["results", "export", "jsonl"])
    @arg_digest(config=config("ScreeningRunView.to_jsonl"))
    def to_jsonl(self, path, *, skip_digestion=False):
        """Export every confirmed original outcome to a fresh UTF-8 JSONL file.

        Parameters
        ----------
        path : str or os.PathLike
            New destination in an existing directory. Existing destinations,
            including symlinks, are never replaced.

        Returns
        -------
        dict
            Detached ``pharmacophoremt.screening-export@1`` receipt containing
            original configuration, output byte count/SHA-256, exported record
            count and pending work count. Full native evidence is retained.

        Notes
        -----
        Streams all confirmations, including negatives and failures, in manifest
        order. A private same-directory file is closed and hashed before exclusive
        hard-link publication; unsupported filesystems fail. Prepublication errors
        attempt cleanup without exposing a partial destination. Postpublication
        cleanup errors carry ``published=True``, ``receipt`` and ``temporary_path``
        in ``ScreeningRunError.extra``. Separate exports are not one transaction.
        Saved query bytes and attempts remain in the authoritative database.
        No science or attribution is executed. Full results can contain geometry;
        callers own their disclosure. This does not qualify power-loss durability.

        Examples
        --------
        >>> with ScreeningRunView.open('run.sqlite3') as view:
        ...     receipt = view.to_jsonl('outcomes.jsonl')
        """
        return _invoke("export JSONL", _exports.export, self, path, "jsonl")

    @signal(tags=["results", "export", "csv"])
    @arg_digest(config=config("ScreeningRunView.to_csv"))
    def to_csv(self, path, *, skip_digestion=False):
        """Export a complete scalar result table to a fresh UTF-8 CSV file.

        Parameters
        ----------
        path : str or os.PathLike
            New destination in an existing directory. Existing destinations,
            including symlinks, are never replaced.

        Returns
        -------
        dict
            Detached ``pharmacophoremt.screening-export@1`` receipt with original
            configuration, output identity and explicit confirmed/pending counts.

        Notes
        -----
        Columns are ``work_key,source_key,occurrence_key,status,ranking_score,
        score_method``. Manifest order, literal identifiers and zero scores are
        preserved; unscored failures have empty score cells. Native geometry,
        units and attribution remain available through ``results()``/``to_jsonl``.
        Publication, cleanup and data-authority semantics match ``to_jsonl``.
        An empty run writes only the header; pending work is not exported.

        Examples
        --------
        >>> with ScreeningRunView.open('run.sqlite3') as view:
        ...     receipt = view.to_csv('outcomes.csv')
        """
        return _invoke("export CSV", _exports.export, self, path, "csv")

    def close(self):
        """Release this read snapshot without changing saved evidence."""
        return _invoke("close saved evidence", self._view.close)

    def __enter__(self):
        _invoke("enter saved evidence", self._view.__enter__)
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()


class _DistributionVersion(argparse.Action):
    """Read distribution metadata only when the version option is requested."""

    def __call__(self, parser, namespace, values, option_string=None):
        from importlib.metadata import PackageNotFoundError, version

        try:
            installed = version("pharmacophoremt")
        except PackageNotFoundError:
            parser.error("No installed PharmacophoreMT distribution metadata found.")
        if not isinstance(installed, str) or not installed.strip():
            parser.error("PharmacophoreMT distribution metadata has no valid version.")
        print(f"PharmacophoreMT distribution {installed}")
        parser.exit()


def main(argv=None):
    """Inspect saved work/progress/ranks or export evidence through the public view.

    Rank/progress/page inspection prints scalar JSON. Explicit work-key detail
    prints full original confirmed evidence; export prints the original API
    receipt. Handled failures exit2 without a success response. Publication
    followed by cleanup/close failure retains a coded JSON receipt on stderr.
    """
    parser = argparse.ArgumentParser(
        description="Inspect or export a saved PharmacophoreMT screening run without rerunning science."
    )
    parser.add_argument(
        "--version",
        action=_DistributionVersion,
        nargs=0,
        help="Show installed distribution metadata without opening a run.",
    )
    parser.add_argument("ledger", type=Path, help="Saved screening-run database.")
    exports = parser.add_mutually_exclusive_group()
    exports.add_argument(
        "--summary",
        action="store_true",
        help="Show saved work/attempt counts without selecting a ranking criterion.",
    )
    exports.add_argument(
        "--work-items",
        action="store_true",
        help="Inspect declared work in manifest order, including unconfirmed entries.",
    )
    exports.add_argument(
        "--sources",
        action="store_true",
        help="Browse exact original source labels, first manifest ordinals and declared work counts.",
    )
    exports.add_argument(
        "--work-key",
        metavar="KEY",
        help="Inspect one exact work key and full confirmed evidence, which can contain geometry.",
    )
    exports.add_argument(
        "--to-jsonl",
        type=Path,
        metavar="FILE",
        help="Export all confirmed original outcomes to a new JSONL file.",
    )
    exports.add_argument(
        "--to-csv",
        type=Path,
        metavar="FILE",
        help="Export all confirmed outcomes to a new scalar CSV file.",
    )
    parser.add_argument(
        "--score-method",
        choices=("seeded_hit@1", "checked_pose_coverage@1"),
        help="Required for ranked inspection; cannot be combined with other modes.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        help="Ranked, work or source inspection; defaults to 10. Pages require a positive limit.",
    )
    parser.add_argument(
        "--offset",
        type=int,
        help="Work or source inspection: nonnegative page offset, default 0.",
    )
    parser.add_argument(
        "--status",
        choices=_store._WORK_STATUSES,
        help="Work inspection only: select exact native status or unconfirmed pending work.",
    )
    parser.add_argument(
        "--source-key",
        metavar="KEY",
        help="Work inspection only: select an exact original source key.",
    )
    parser.add_argument(
        "--allow-legacy",
        action="store_true",
        help="Explicitly admit read-only legacy reference-ledger@1 files.",
    )
    arguments = parser.parse_args(argv)
    if arguments.status is not None and not arguments.work_items:
        parser.error("--status is only valid with --work-items")
    if arguments.source_key is not None:
        if not arguments.work_items:
            parser.error("--source-key is only valid with --work-items")
        try:
            _store._key(arguments.source_key, "source_key")
        except ValueError as error:
            parser.error(str(error))
    exporting = arguments.to_jsonl is not None or arguments.to_csv is not None
    detail = arguments.work_key is not None
    ranked = not (
        exporting
        or arguments.summary
        or arguments.work_items
        or arguments.sources
        or detail
    )
    if not (ranked or arguments.work_items or arguments.sources) and (
        arguments.score_method is not None or arguments.limit is not None
    ):
        parser.error("--score-method and --limit are only valid for ranked inspection")
    if ranked and arguments.score_method is None:
        parser.error("--score-method is required for ranked inspection")
    if arguments.offset is not None and not (arguments.work_items or arguments.sources):
        parser.error("--offset is only valid with --work-items or --sources")
    if detail and not arguments.work_key.strip():
        parser.error("--work-key requires a nonempty opaque key")
    if arguments.work_items:
        if arguments.score_method is not None:
            parser.error("--score-method is only valid for ranked inspection")
        if arguments.limit is not None and arguments.limit <= 0:
            parser.error("--work-items requires a positive --limit")
        if arguments.offset is not None and arguments.offset < 0:
            parser.error("--work-items requires a nonnegative --offset")
    if arguments.sources:
        if arguments.score_method is not None:
            parser.error("--score-method is only valid for ranked inspection")
        if arguments.limit is not None and arguments.limit <= 0:
            parser.error("--sources requires a positive --limit")
        if arguments.offset is not None and arguments.offset < 0:
            parser.error("--sources requires a nonnegative --offset")
    receipt = None
    try:
        with ScreeningRunView.open(
            arguments.ledger, allow_legacy=arguments.allow_legacy
        ) as view:
            if arguments.summary:
                result = view.progress()
            elif detail:
                result = view.work_item(arguments.work_key)
            elif arguments.sources:
                configuration = view.configuration
                offset = 0 if arguments.offset is None else arguments.offset
                limit = 10 if arguments.limit is None else arguments.limit
                records = []
                count = 0
                with closing(view.source_items()) as source:
                    for record in source:
                        if offset <= count < offset + limit:
                            records.append(record)
                        count += 1
                next_offset = offset + len(records)
                result = dict(
                    format="pharmacophoremt.screening-source-page@1",
                    run_id=configuration["run_id"],
                    run_format=configuration["format"],
                    work_sha256=configuration["work_sha256"],
                    declared_work=configuration["work_count"],
                    declared_sources=count,
                    offset=offset,
                    limit=limit,
                    next_offset=next_offset if next_offset < count else None,
                    records=records,
                )
            elif arguments.work_items:
                configuration = view.configuration
                count = configuration["work_count"]
                if arguments.source_key is None and arguments.status is not None:
                    count = view.progress()["counts"][arguments.status + "_work"]
                offset = 0 if arguments.offset is None else arguments.offset
                limit = 10 if arguments.limit is None else arguments.limit
                records = []
                if arguments.source_key is not None:
                    options = {"source_key": arguments.source_key}
                    if arguments.status is not None:
                        options["status"] = arguments.status
                    count = 0
                    with closing(view.work_items(**options)) as source:
                        for record in source:
                            if offset <= count < offset + limit:
                                records.append(record)
                            count += 1
                elif offset < count:
                    source = (
                        view.work_items()
                        if arguments.status is None
                        else view.work_items(status=arguments.status)
                    )
                    with closing(source):
                        records = list(
                            islice(source, offset, min(offset + limit, count))
                        )
                next_offset = offset + len(records)
                result = dict(
                    format="pharmacophoremt.screening-work-page@1",
                    run_id=configuration["run_id"],
                    run_format=configuration["format"],
                    work_sha256=configuration["work_sha256"],
                    declared_work=configuration["work_count"],
                    offset=offset,
                    limit=limit,
                    next_offset=next_offset if next_offset < count else None,
                    records=records,
                )
                if arguments.source_key is not None:
                    result.update(
                        format="pharmacophoremt.screening-work-selection@2",
                        source_key=arguments.source_key,
                        status=arguments.status,
                        selected_work=count,
                    )
                elif arguments.status is not None:
                    result.update(
                        format="pharmacophoremt.screening-work-selection@1",
                        status=arguments.status,
                        selected_work=count,
                    )
            elif arguments.to_jsonl is not None:
                result = receipt = view.to_jsonl(arguments.to_jsonl)
            elif arguments.to_csv is not None:
                result = receipt = view.to_csv(arguments.to_csv)
            else:
                result = view.top_results(
                    score_method=arguments.score_method,
                    limit=10 if arguments.limit is None else arguments.limit,
                )
        if ranked:
            result["records"] = [
                {
                    "manifest_ordinal": record["manifest_ordinal"],
                    **{
                        name: record["outcome"][name]
                        for name in (
                            "work_key",
                            "source_key",
                            "occurrence_key",
                            "ranking_score",
                            "score_method",
                        )
                    },
                    "status": record["outcome"]["native_result"]["status"],
                }
                for record in result["records"]
            ]
        encoded = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False)
    except (ScreeningRunError, OSError, ValueError, sqlite3.Error) as error:
        context = getattr(error, "extra", {})
        if context.get("published") is True:
            receipt = context["receipt"]
        if receipt is not None:
            print(
                json.dumps(
                    {
                        "code": getattr(error, "code", None),
                        "error": str(error),
                        "published": True,
                        "receipt": receipt,
                        "temporary_path": context.get("temporary_path"),
                    },
                    ensure_ascii=False,
                    allow_nan=False,
                ),
                file=sys.stderr,
            )
        parser.error(str(error))
    print(encoded)
    return 0
